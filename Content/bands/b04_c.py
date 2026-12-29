from authoring import exercise


def _row(values):
    return " ".join(map(str, values))


def _gen_band(rng, i):
    n = rng.randint(2, 9) if i < 10 else 900
    top = 8 if i < 10 else 10**9
    a = [rng.randint(0, top) for _ in range(n)]
    lo = rng.randint(0, 2 * top)
    hi = rng.randint(lo, min(2 * top, lo + top // 2))
    return f"{n} {lo} {hi}\n{_row(a)}\n"


exercise(
    id="B04-E01", slot="guided", title="A pair in the comfort range", family="pair-sum-band", skill="two-pointers", level=1200, minutes=18,
    statement="""
    A tandem rental pairs two riders on one bike. The frame feels right only when their combined weight is at least `lo` and at most `hi`.

    Riders are listed in the order they arrived. Count the pairs of different riders whose combined weight is inside the range. Two riders with the same weight are still two riders.
    """,
    input="First line: `n lo hi`. Second line: `n` weights.",
    output="The number of pairs, as one integer.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ weight ≤ 10^9, 0 ≤ lo ≤ hi ≤ 2·10^9",
    samples=["5 7 10\n6 1 8 3 4\n", "4 10 10\n5 5 5 5\n"],
    tests=["1 0 100\n7\n", "2 5 5\n2 3\n", "3 0 0\n0 0 0\n", "4 1 3\n9 9 9 9\n", "2 1999999999 2000000000\n1000000000 1000000000\n", "6 4 4\n1 3 2 2 3 1\n"],
    gen=_gen_band, n=11,
    solution="""
    import sys

    def at_most(a, limit):
        left, right = 0, len(a) - 1
        count = 0
        while left < right:
            if a[left] + a[right] <= limit:
                count += right - left
                left += 1
            else:
                right -= 1
        return count

    data = list(map(int, sys.stdin.read().split()))
    n, lo, hi = data[:3]
    a = sorted(data[3:3 + n])
    print(at_most(a, hi) - at_most(a, lo - 1))
    """,
    oracle="""
    n, lo, hi = map(int, input().split())
    a = list(map(int, input().split()))
    good = 0
    for i in range(n):
        for j in range(i):
            if lo <= a[i] + a[j] <= hi:
                good += 1
    print(good)
    """,
    wrong=[("subtracts the pairs at lo as well", """
    def at_most(a, limit):
        left, right, count = 0, len(a) - 1, 0
        while left < right:
            if a[left] + a[right] <= limit:
                count += right - left
                left += 1
            else:
                right -= 1
        return count
    n, lo, hi = map(int, input().split())
    a = sorted(map(int, input().split()))
    print(at_most(a, hi) - at_most(a, lo))
    """), ("forgets to sort", """
    def at_most(a, limit):
        left, right, count = 0, len(a) - 1, 0
        while left < right:
            if a[left] + a[right] <= limit:
                count += right - left
                left += 1
            else:
                right -= 1
        return count
    n, lo, hi = map(int, input().split())
    a = list(map(int, input().split()))
    print(at_most(a, hi) - at_most(a, lo - 1))
    """), ("counts one pair per move", """
    n, lo, hi = map(int, input().split())
    a = sorted(map(int, input().split()))
    left, right, count = 0, n - 1, 0
    while left < right:
        s = a[left] + a[right]
        if s > hi:
            right -= 1
        elif s < lo:
            left += 1
        else:
            count += 1
            left += 1
    print(count)
    """)],
    hints=[
        "You need a count of pairs, not the pairs themselves. Which pairs are inside `lo..hi` but not below `lo`?",
        "Four riders of weight 5 and the range 10 to 10. All 6 pairs count. A method that finishes a rider after one pair will report too few.",
        "Pairs in the range = pairs with sum at most `hi`, minus pairs with sum at most `lo − 1`.",
        "Sort the weights. Order is what lets one check settle a whole group of pairs. No extra structure is needed.",
        "Write a function that counts pairs with sum at most a limit, using one pointer at each end. Call it twice and subtract.",
        "Inside the function, when the ends fit: `count += right - left`, then `left += 1`. The final line subtracts `at_most(a, lo - 1)`.",
    ],
    proof="""
    When the two ends fit under the limit, the left value fits with every position up to right, so right − left pairs are settled and left is finished. When they do not fit, the right value fails with every remaining partner, because all of those are at least the left value. So at_most counts each fitting pair exactly once.

    All sums are integers. The pairs with sum at most hi split into those with sum at most lo − 1 and those from lo to hi, so the difference is the answer.
    """,
    complexity="O(n log n) time for sorting plus O(n) for two walks. O(n) memory for the sorted copy.",
    failure="Subtracting the pairs with sum at most `lo`. That removes the pairs that hit `lo` exactly, although they belong to the range.",
    transfer_q="Weights may now be negative, for example with counterweights. Does any step of the argument use that weights are positive?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    #include <vector>

    long long atMost(const std::vector<long long>& a, long long limit) {
        long long left = 0, right = static_cast<long long>(a.size()) - 1, count = 0;
        while (left < right) {
            if (a[left] + a[right] <= limit) {
                count += right - left;
                ++left;
            } else {
                --right;
            }
        }
        return count;
    }

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::size_t n;
        long long lo, hi;
        if (!(std::cin >> n >> lo >> hi)) return 1;
        std::vector<long long> a(n);
        for (auto& x : a) std::cin >> x;
        std::sort(a.begin(), a.end());
        std::cout << atMost(a, hi) - atMost(a, lo - 1) << '\n';
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn at_most(a: &[i64], limit: i64) -> u64 {
        let (mut left, mut right) = (0_usize, a.len().saturating_sub(1));
        let mut count = 0_u64;
        while left < right {
            if a[left] + a[right] <= limit {
                count += (right - left) as u64;
                left += 1;
            } else {
                right -= 1;
            }
        }
        count
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|t| t.parse::<i64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let lo = numbers.next().expect("lo");
        let hi = numbers.next().expect("hi");
        let mut a: Vec<i64> = numbers.take(n).collect();
        a.sort_unstable();
        println!("{}", at_most(&a, hi) - at_most(&a, lo - 1));
    }
    """,
)


def _gen_calm(rng, i):
    n = rng.randint(2, 9) if i < 9 else 1500
    k = rng.randint(2, n) if i < 9 else 40
    top = 4 if i < 9 else 9
    return f"{n} {k}\n{_row(rng.randint(-top, top) for _ in range(n))}\n"


exercise(
    id="B04-E02", slot="guided", title="The calmest stretch", family="calmest-stretch", skill="fixed-window", level=1220, minutes=18,
    statement="""
    A lab logs the temperature once a day for `n` days. An experiment needs `k` days in a row with as little movement as possible.

    The **restlessness** of `k` days in a row is the sum of the absolute changes from each of those days to the next one, staying inside the stretch. Find the calmest stretch. If several are equally calm, choose the one that starts earliest.
    """,
    input="First line: `n k`. Second line: `n` temperatures.",
    output="Two integers: the first day of the stretch (days are numbered from 1) and its restlessness.",
    constraints="2 ≤ k ≤ n ≤ 200,000, −10^9 ≤ temperature ≤ 10^9",
    samples=["6 3\n4 9 7 8 8 1\n", "4 4\n1 3 2 2\n"],
    tests=["2 2\n5 -5\n", "5 2\n1 2 3 4 5\n", "5 3\n7 7 7 7 7\n", "6 2\n0 10 0 10 10 0\n", "4 3\n-1000000000 1000000000 -1000000000 1000000000\n", "7 3\n9 1 5 5 4 4 4\n"],
    gen=_gen_calm, n=10,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    t = data[2:2 + n]
    change = [abs(t[i + 1] - t[i]) for i in range(n - 1)]
    width = k - 1
    total = sum(change[:width])
    best, start = total, 0
    for i in range(width, n - 1):
        total += change[i] - change[i - width]
        if total < best:
            best, start = total, i - width + 1
    print(start + 1, best)
    """,
    oracle="""
    n, k = map(int, input().split())
    t = list(map(int, input().split()))
    options = []
    for s in range(n - k + 1):
        days = t[s:s + k]
        options.append((sum(abs(x - y) for x, y in zip(days, days[1:])), s + 1))
    cost, day = min(options)
    print(day, cost)
    """,
    wrong=[("slides over k changes instead of k − 1", """
    n, k = map(int, input().split())
    t = list(map(int, input().split()))
    change = [abs(t[i + 1] - t[i]) for i in range(n - 1)]
    total = sum(change[:k])
    best, start = total, 0
    for i in range(k, n - 1):
        total += change[i] - change[i - k]
        if total < best:
            best, start = total, i - k + 1
    print(start + 1, best)
    """), ("a later tie replaces the earlier stretch", """
    n, k = map(int, input().split())
    t = list(map(int, input().split()))
    change = [abs(t[i + 1] - t[i]) for i in range(n - 1)]
    w = k - 1
    total = sum(change[:w])
    best, start = total, 0
    for i in range(w, n - 1):
        total += change[i] - change[i - w]
        if total <= best:
            best, start = total, i - w + 1
    print(start + 1, best)
    """), ("compares only the first and last day", """
    n, k = map(int, input().split())
    t = list(map(int, input().split()))
    best = min((abs(t[s + k - 1] - t[s]), s + 1) for s in range(n - k + 1))
    print(best[1], best[0])
    """)],
    hints=[
        "How many changes happen *inside* a stretch of k days? Count them for k = 2.",
        "Temperatures 4, 9, 7 with k = 3 have the changes 5 and 2. Three days, two changes.",
        "Turn the list of days into a list of changes. A stretch of k days is a block of k − 1 neighbours in that second list.",
        "One running total is enough. When the block moves, one change enters and one leaves.",
        "Build the changes. Sum the first k − 1. Slide, compare with `<` so the earliest stretch survives, and remember the start.",
        "With `width = k - 1`, the update is `total += change[i] - change[i - width]`, and the new start is `i - width + 1`.",
    ],
    proof="""
    A stretch starting at day s contains exactly the changes at positions s to s + k − 2 of the change list, which is a block of k − 1 neighbours. Every such block is visited once, and the running total equals its sum because one value enters and one leaves per step.

    The best is replaced only by a strictly smaller total, and starts are visited in increasing order, so ties keep the earliest start.
    """,
    complexity="O(n) time. O(n) memory for the change list, which could be reduced to O(1) by computing changes on the fly.",
    failure="Sliding over k changes. The last of them connects the stretch to the day after it, which is not part of the experiment.",
    transfer_q="Restlessness now means highest minus lowest temperature in the stretch. Why can one addition and one subtraction no longer update it?",
)


def _gen_budget(rng, i):
    if i >= 11:
        return f"1500 5000\n{_row(rng.randint(0, 60) for _ in range(1500))}\n"
    n = rng.randint(1, 14)
    return f"{n} {rng.randint(0, 14)}\n{_row(rng.choice([0, 1, 2, 3, 5, 9]) for _ in range(n))}\n"


exercise(
    id="B04-E03", slot="guided", title="Longest stay on a budget", family="longest-within-budget", skill="variable-window", level=1250, minutes=16,
    statement="""
    A guest house publishes the price of each of the next `n` nights. Some nights are free. You want to stay as many nights **in a row** as possible, on any dates, without spending more than `b` in total.

    Print the largest possible number of nights. If even the cheapest single night is too expensive, the answer is 0.
    """,
    input="First line: `n b`. Second line: `n` prices.",
    output="One integer, the largest number of nights in a row.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ b ≤ 10^15, 0 ≤ price ≤ 10^9",
    samples=["6 7\n4 1 3 2 6 1\n", "3 2\n5 5 5\n"],
    tests=["1 0\n0\n", "1 0\n1\n", "5 0\n0 0 3 0 0\n", "5 100\n1 2 3 4 5\n", "7 6\n9 1 1 1 1 1 1\n", "6 5\n1 9 1 9 1 1\n", "6 6\n4 1 2 1 1 1\n", "4 3000000000\n1000000000 1000000000 1000000000 1000000000\n"],
    gen=_gen_budget, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, b = data[:2]
    price = data[2:2 + n]
    left = total = best = 0
    for right in range(n):
        total += price[right]
        while total > b:
            total -= price[left]
            left += 1
        best = max(best, right - left + 1)
    print(best)
    """,
    oracle="""
    n, b = map(int, input().split())
    p = list(map(int, input().split()))
    best = 0
    for i in range(n):
        spent = 0
        for j in range(i, n):
            spent += p[j]
            if spent > b:
                break
            best = max(best, j - i + 1)
    print(best)
    """,
    wrong=[("empties the whole stay when the budget breaks", """
    n, b = map(int, input().split())
    p = list(map(int, input().split()))
    best = run = total = 0
    for x in p:
        total += x
        run += 1
        if total > b:
            total = 0
            run = 0
        best = max(best, run)
    print(best)
    """), ("picks the cheapest nights, not nights in a row", """
    n, b = map(int, input().split())
    p = sorted(map(int, input().split()))
    best = total = 0
    for x in p:
        if total + x > b:
            break
        total += x
        best += 1
    print(best)
    """), ("refuses to spend the exact budget", """
    n, b = map(int, input().split())
    p = list(map(int, input().split()))
    left = total = best = 0
    for right in range(n):
        total += p[right]
        while total >= b and left <= right:
            total -= p[left]
            left += 1
        best = max(best, right - left + 1)
    print(best)
    """)],
    hints=[
        "The nights must be neighbours. Is the length given, or is it what you are looking for?",
        "Prices 4 1 3 2 with budget 7. After 4 + 1 + 3 = 8 you are over. How little can you give up to be within budget again?",
        "For each last night, keep the earliest first night that still fits the budget. As the last night moves on, that first night never moves back.",
        "Two positions and one running total. No list of totals is needed.",
        "Add the new night. While the total is above b, remove the leftmost night. Then record the length.",
        "`while total > b:` removes `price[left]` and advances `left`. After it, the length is `right - left + 1`.",
    ],
    proof="""
    Prices are never negative, so extending a stay never makes it cheaper. If the stay from left to right is over budget, every longer stay with the same first night is over budget too, and left can be dropped for good.

    After shrinking, left is the earliest first night that works for this right, so right − left + 1 is the longest stay ending there. The maximum over all right ends is the answer. A single night above the budget leaves an empty stay of length 0.
    """,
    complexity="O(n) time, because each position enters once and leaves at most once. O(1) extra memory.",
    failure="Starting again from an empty stay when the budget breaks. Dropping one early night is often enough.",
    transfer_q="Some nights now pay you, so prices can be negative. Show a short list where this method gives a wrong answer.",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    #include <vector>

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::size_t n;
        long long budget;
        if (!(std::cin >> n >> budget)) return 1;
        std::vector<long long> price(n);
        for (auto& p : price) std::cin >> p;
        std::size_t left = 0, best = 0;
        long long total = 0;
        for (std::size_t right = 0; right < n; ++right) {
            total += price[right];
            while (total > budget) {
                total -= price[left];
                ++left;
            }
            best = std::max(best, right + 1 - left);
        }
        std::cout << best << '\n';
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|t| t.parse::<i64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let budget = numbers.next().expect("budget");
        let price: Vec<i64> = numbers.take(n).collect();
        let (mut left, mut best) = (0_usize, 0_usize);
        let mut total = 0_i64;
        for right in 0..n {
            total += price[right];
            while total > budget {
                total -= price[left];
                left += 1;
            }
            best = best.max(right + 1 - left);
        }
        println!("{best}");
    }
    """,
)


def _gen_gaps(rng, i):
    day = rng.randint(4, 24)
    n = rng.randint(0, 6)
    rows = []
    for _ in range(n):
        s = rng.randint(0, day - 1)
        rows.append(f"{s} {rng.randint(s + 1, day if rng.random() < 0.3 else min(day, s + 3))}")
    return "\n".join([f"{day} {n} {rng.randint(1, 4)}", *rows]) + "\n"


exercise(
    id="B04-E04", slot="guided", title="Room for the cleaning crew", family="interval-gaps", skill="intervals", level=1250, minutes=18,
    statement="""
    A hall is open from minute 0 to minute `D`. It has `n` bookings. A booking `s e` uses the hall from minute `s` up to, but not including, minute `e`. The booking list comes from several offices, so bookings can overlap and are in no particular order.

    The cleaning crew needs a free gap of at least `g` minutes. A gap is a longest possible stretch of free time inside opening hours. Print how many gaps are long enough, and the length of the longest gap (0 if the hall is never free).
    """,
    input="First line: `D n g`. Then `n` lines `s e`.",
    output="Two integers: the number of gaps of at least `g` minutes, and the length of the longest gap.",
    constraints="1 ≤ D ≤ 10^9, 0 ≤ n ≤ 200,000, 1 ≤ g ≤ D, 0 ≤ s < e ≤ D",
    samples=["20 3 3\n10 12\n2 5\n4 8\n", "10 0 4\n"],
    tests=["10 1 1\n0 10\n", "10 2 1\n0 5\n5 10\n", "12 2 2\n1 9\n3 4\n", "9 1 3\n3 6\n", "1000000000 2 400000000\n0 1\n500000000 500000001\n", "15 3 5\n5 6\n5 10\n5 7\n", "30 4 3\n2 20\n3 5\n8 9\n25 26\n", "20 3 2\n0 15\n1 2\n17 18\n"],
    gen=_gen_gaps, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    day, n, need = data[:3]
    bookings = sorted(zip(data[3::2], data[4::2]))
    busy_until = 0
    count = longest = 0
    for start, end in bookings + [(day, day)]:
        gap = start - busy_until
        if gap >= need:
            count += 1
        longest = max(longest, gap)
        busy_until = max(busy_until, end)
    print(count, longest)
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    day, n, need = data[:3]
    spans = [(data[3 + 2 * i], data[4 + 2 * i]) for i in range(n)]
    cuts = sorted({0, day, *(x for s in spans for x in s)})
    runs, free = [], 0
    for a, b in zip(cuts, cuts[1:]):
        if any(s <= a and b <= e for s, e in spans):
            runs.append(free)
            free = 0
        else:
            free += b - a
    runs.append(free)
    print(sum(r >= need for r in runs), max(runs))
    """,
    wrong=[("trusts the end of the latest booking", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    day, n, need = data[:3]
    b = sorted(zip(data[3::2], data[4::2]))
    until = count = longest = 0
    for s, e in b + [(day, day)]:
        gap = s - until
        count += gap >= need
        longest = max(longest, gap)
        until = e
    print(count, longest)
    """), ("forgets the time after the last booking", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    day, n, need = data[:3]
    b = sorted(zip(data[3::2], data[4::2]))
    until = count = longest = 0
    for s, e in b:
        gap = s - until
        count += gap >= need
        longest = max(longest, gap)
        until = max(until, e)
    print(count, longest)
    """)],
    hints=[
        "Where can free time be? List the places: before the first booking, between bookings, and one more.",
        "Bookings 1–9 and 3–4 in a day of 12. The only gaps are 0–1 and 9–12. What goes wrong if you measure from 4?",
        "Go through the bookings by start and keep the latest minute known to be busy so far. A gap opens when the next start is beyond it.",
        "Sort the pairs. One number, `busy_until`, replaces the list of merged blocks.",
        "For each booking: gap = start − busy_until, test it, then raise busy_until if this booking ends later. Finish with the closing time.",
        "Adding a last booking `(day, day)` handles the evening without a special case. The update is `busy_until = max(busy_until, end)`.",
    ],
    proof="""
    Bookings are visited by start time. busy_until is the latest end seen so far, and all time before it has been classified. If the next start is later, nothing covers the minutes from busy_until to that start: earlier bookings have ended and later ones start no earlier. So that stretch is a complete gap. If it is not later, there is no free time to report.

    The extra entry at closing time turns the evening into an ordinary gap. A gap with zero or negative length is never counted, because g ≥ 1, and never becomes the longest, because that starts at 0.
    """,
    complexity="O(n log n) time for sorting, O(n) memory for the bookings.",
    failure="Setting the busy time to the end of the latest booking. A short booking inside a long one then opens a gap that does not exist.",
    transfer_q="Cleaning may also use the last 5 minutes of a booking. How do you change the input before running the same algorithm?",
)


def _gen_count_range(rng, i):
    if i >= 11:
        a = sorted(rng.randint(-10**9, 10**9) for _ in range(1500))
        q = 300
        pairs = [sorted((rng.randint(-10**9, 10**9), rng.randint(-10**9, 10**9))) for _ in range(q)]
    else:
        a = sorted(rng.randint(-4, 6) for _ in range(rng.randint(1, 10)))
        pairs = [sorted((rng.randint(-6, 8), rng.randint(-6, 8))) for _ in range(rng.randint(1, 6))]
    return "\n".join([f"{len(a)} {len(pairs)}", _row(a), *(_row(p) for p in pairs)]) + "\n"


exercise(
    id="B04-E05", slot="guided", title="How many readings in between?", family="count-in-range-sorted", skill="binary-search", level=1260, minutes=18,
    statement="""
    A sensor archive holds `n` readings, already in nondecreasing order. Engineers send `q` questions. Each question gives `l` and `r` and asks how many readings `x` satisfy `l ≤ x ≤ r`.

    Repeated readings count separately. The archive is large, so scanning it for every question is too slow.
    """,
    input="First line: `n q`. Second line: `n` readings in nondecreasing order. Then `q` lines `l r`.",
    output="One count per line, in the order of the questions.",
    constraints="1 ≤ n, q ≤ 100,000, −10^9 ≤ reading, l, r ≤ 10^9, l ≤ r",
    samples=["6 3\n2 4 4 7 9 12\n4 9\n5 6\n0 100\n"],
    tests=["1 3\n5\n5 5\n6 9\n1 4\n", "5 2\n3 3 3 3 3\n3 3\n1 2\n", "4 2\n-1000000000 -1 1 1000000000\n-1000000000 1000000000\n0 0\n", "3 1\n1 2 3\n4 9\n", "3 1\n1 2 3\n3 3\n", "2 2\n1 9\n2 8\n1 8\n"],
    gen=_gen_count_range, n=12,
    solution="""
    import sys

    def first_at_least(a, x):
        lo, hi = 0, len(a)
        while lo < hi:
            mid = (lo + hi) // 2
            if a[mid] >= x:
                hi = mid
            else:
                lo = mid + 1
        return lo

    data = list(map(int, sys.stdin.buffer.read().split()))
    n, q = data[:2]
    a = data[2:2 + n]
    out = []
    for i in range(2 + n, 2 + n + 2 * q, 2):
        l, r = data[i], data[i + 1]
        out.append(first_at_least(a, r + 1) - first_at_least(a, l))
    print("\\n".join(map(str, out)))
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    a = data[2:2 + n]
    rest = data[2 + n:]
    for l, r in zip(rest[::2], rest[1::2]):
        print(sum(1 for x in a if l <= x <= r))
    """,
    wrong=[("loses readings equal to r", """
    import sys
    from bisect import bisect_left
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    a = data[2:2 + n]
    rest = data[2 + n:]
    for l, r in zip(rest[::2], rest[1::2]):
        print(bisect_left(a, r) - bisect_left(a, l))
    """), ("the range starts at n − 1, so “none” is impossible", """
    import sys
    def first_at_least(a, x):
        lo, hi = 0, len(a) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if a[mid] >= x:
                hi = mid
            else:
                lo = mid + 1
        return lo
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    a = data[2:2 + n]
    rest = data[2 + n:]
    for l, r in zip(rest[::2], rest[1::2]):
        print(first_at_least(a, r + 1) - first_at_least(a, l))
    """), ("counts positions between two hits without the last one", """
    import sys
    from bisect import bisect_left, bisect_right
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    a = data[2:2 + n]
    rest = data[2 + n:]
    for l, r in zip(rest[::2], rest[1::2]):
        print(max(0, bisect_right(a, r) - 1 - bisect_left(a, l)))
    """)],
    hints=[
        "The readings you want sit next to each other in the archive. What do you need to know about that block?",
        "Archive 3 3 3 and the question 3 to 3. The answer is 3. A search that stops at any 3 is not enough.",
        "Count of readings in the block = position of the first reading above r − position of the first reading at least l.",
        "The archive is sorted, so “is this reading at least x?” is monotone and can be answered by halving. No copy or dictionary is needed.",
        "Write one function that returns the first position with a value at least x, or n. Use it for l and for r + 1. Subtract.",
        "Inside: `lo, hi = 0, len(a)`. A yes at mid gives `hi = mid`, a no gives `lo = mid + 1`.",
    ],
    proof="""
    Let F(x) be the first position whose reading is at least x, or n if there is none. Because the archive is sorted, exactly F(x) readings are below x. The readings are integers, so those at most r are exactly those below r + 1. The readings from l to r number F(r + 1) − F(l).

    The search keeps two promises: everything before lo is below x, and everything from hi on is at least x. The gap shrinks each turn, so it ends at F(x).
    """,
    complexity="O(n + q log n) time, about 17 steps per search for n = 100,000. O(n) memory.",
    failure="Searching for r itself on the right side. That excludes every reading equal to r.",
    transfer_q="Readings may now be decimals. The step from r to r + 1 no longer works. What would you search for instead?",
    cpp=r"""
    #include <iostream>
    #include <vector>

    std::size_t firstAtLeast(const std::vector<long long>& a, long long x) {
        std::size_t lo = 0, hi = a.size();
        while (lo < hi) {
            std::size_t mid = lo + (hi - lo) / 2;
            if (a[mid] >= x) {
                hi = mid;
            } else {
                lo = mid + 1;
            }
        }
        return lo;
    }

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::size_t n, q;
        if (!(std::cin >> n >> q)) return 1;
        std::vector<long long> a(n);
        for (auto& x : a) std::cin >> x;
        while (q--) {
            long long l, r;
            std::cin >> l >> r;
            std::cout << firstAtLeast(a, r + 1) - firstAtLeast(a, l) << '\n';
        }
    }
    """,
    rust=r"""
    use std::fmt::Write;
    use std::io::{self, Read};

    fn first_at_least(a: &[i64], x: i64) -> usize {
        let (mut lo, mut hi) = (0_usize, a.len());
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            if a[mid] >= x {
                hi = mid;
            } else {
                lo = mid + 1;
            }
        }
        lo
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|t| t.parse::<i64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let q = numbers.next().expect("q") as usize;
        let a: Vec<i64> = numbers.by_ref().take(n).collect();
        let mut out = String::new();
        for _ in 0..q {
            let l = numbers.next().expect("l");
            let r = numbers.next().expect("r");
            writeln!(out, "{}", first_at_least(&a, r + 1) - first_at_least(&a, l)).expect("write");
        }
        print!("{out}");
    }
    """,
)


def _gen_order_pairs(rng, i):
    a, b = rng.randint(0, 7), rng.randint(0, 7)
    if a + b == 0:
        a = 1
    if i == 11:
        a, b = 30, 25
    return f"{a} {b} {rng.randint(0, a * b + (1 if i % 4 == 0 else 0))}\n"


exercise(
    id="B04-E06", slot="guided", title="Exactly k early arrivals", family="b04-exact-order-pairs", skill="constructive-reasoning", level=1320, minutes=22,
    statement="""
    A photographer lines up `a` adults and `b` children. Count every pair made of one adult and one child in which the adult stands somewhere to the left of the child. The client wants this number to be exactly `k`.

    Write the line as a string of `A` and `C`. If several lines work, print any of them. If none works, print `IMPOSSIBLE`.
    """,
    input="Three integers `a b k` on one line.",
    output="A string with exactly `a` letters `A` and `b` letters `C`, or `IMPOSSIBLE`.",
    constraints="0 ≤ a, b ≤ 1000, a + b ≥ 1, 0 ≤ k ≤ 2,000,000",
    samples=["2 3 4\n", "1 1 2\n"],
    tests=["3 0 0\n", "0 4 0\n", "3 0 1\n", "2 2 4\n", "2 2 0\n", "3 3 5\n", "1 5 3\n", "5 1 3\n", "2 3 7\n", "4 3 12\n"],
    gen=_gen_order_pairs, n=12,
    checker="""
    def check(inp, out, expected):
        a, b, k = map(int, inp.split())
        words = out.split()
        if len(words) != 1:
            return False
        line = words[0]
        if expected.split() == ["IMPOSSIBLE"] or line == "IMPOSSIBLE":
            return expected.split() == [line]
        if line.count("A") != a or line.count("C") != b or len(line) != a + b:
            return False
        adults = pairs = 0
        for ch in line:
            if ch == "A":
                adults += 1
            else:
                pairs += adults
        return pairs == k
    """,
    solution="""
    a, b, k = map(int, input().split())
    if k > a * b:
        print("IMPOSSIBLE")
    elif b == 0:
        print("A" * a)
    else:
        full, rest = divmod(k, b)
        line = "A" * full
        if rest:
            line += "C" * (b - rest) + "A" + "C" * rest
            line += "A" * (a - full - 1)
        else:
            line += "C" * b + "A" * (a - full)
        print(line)
    """,
    oracle="""
    a, b, k = map(int, input().split())
    line = list("A" * a + "C" * b)
    pairs = a * b
    if k > pairs:
        print("IMPOSSIBLE")
    else:
        while pairs > k:
            i = "".join(line).index("AC")
            line[i], line[i + 1] = "C", "A"
            pairs -= 1
        print("".join(line))
    """,
    wrong=[("gives up unless k is a multiple of the children", """
    a, b, k = map(int, input().split())
    if b == 0:
        print("A" * a if k == 0 else "IMPOSSIBLE")
    elif k % b or k // b > a:
        print("IMPOSSIBLE")
    else:
        print("A" * (k // b) + "C" * b + "A" * (a - k // b))
    """), ("puts the odd adult on the wrong side", """
    a, b, k = map(int, input().split())
    if k > a * b:
        print("IMPOSSIBLE")
    elif b == 0:
        print("A" * a)
    else:
        full, rest = divmod(k, b)
        if rest:
            print("A" * full + "C" * rest + "A" + "C" * (b - rest) + "A" * (a - full - 1))
        else:
            print("A" * full + "C" * b + "A" * (a - full))
    """)],
    hints=[
        "What are the smallest and the largest number of adult-before-child pairs for given a and b?",
        "Two adults and three children, k = 4. An adult at the far left makes 3 pairs. The other adult must make exactly 1.",
        "Each adult contributes the number of children to their right, which is any value from 0 to b. The total is the sum of these contributions.",
        "No data structure. Think of k as full groups of b plus a remainder.",
        "If k > a·b, it is impossible. Otherwise, k // b adults stand in front, one adult stands so that k mod b children are behind them, and the rest stand at the end.",
        "With `full, rest = divmod(k, b)`, the middle part is `\"C\" * (b - rest) + \"A\" + \"C\" * rest`. Handle b = 0 before dividing.",
    ],
    proof="""
    Each of the a adults can be in front of at most b children, so k ≤ a·b is necessary. If k ≤ a·b, write k = full·b + rest with 0 ≤ rest < b. The first full adults are in front of all b children and contribute full·b. If rest > 0, then full < a, so one more adult exists. That adult has exactly rest children to the right. The remaining adults stand at the end and contribute 0. The total is k, so the condition is also sufficient.
    """,
    complexity="O(a + b) time and memory, the size of the output.",
    failure="Declaring values of k impossible because the obvious pattern misses them. Only k > a·b is impossible.",
    transfer_q="The client also wants the line to start with a child. Which values of k are possible now?",
)


def _gen_power(rng, i):
    n = rng.randint(1, 9) if i < 10 else 60
    p = list(range(1, n + 1))
    rng.shuffle(p)
    k = rng.randint(0, 12) if i % 2 else rng.randint(10**17, 10**18)
    return f"{n} {k}\n{_row(p)}\n"


exercise(
    id="B04-E07", slot="guided", title="The tireless shuffling machine", family="permutation-power", skill="permutation-cycles", level=1350, minutes=22,
    statement="""
    A machine shuffles a row of `n` cards in the same way every time: the card at position `i` moves to position `p[i]`. At the start, card 1 is at position 1, card 2 at position 2, and so on.

    The machine runs `k` times. Print the row afterwards: which card is at position 1, which at position 2, up to position `n`. The number `k` can be far too large to repeat the shuffle.
    """,
    input="First line: `n k`. Second line: `p[1] … p[n]`, each number from 1 to `n` exactly once.",
    output="`n` integers: the card at each position after `k` shuffles.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ k ≤ 10^18",
    samples=["5 1\n3 1 2 5 4\n", "5 1000000000000000000\n3 1 2 5 4\n"],
    tests=["1 7\n1\n", "4 0\n2 3 4 1\n", "4 3\n2 3 4 1\n", "6 4\n2 1 4 3 6 5\n", "3 2\n2 3 1\n", "6 5\n2 3 1 5 4 6\n", "7 6\n2 3 4 5 6 7 1\n"],
    gen=_gen_power, n=11,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    p = [x - 1 for x in data[2:2 + n]]
    row = [0] * n
    seen = [False] * n
    for start in range(n):
        if seen[start]:
            continue
        loop = []
        spot = start
        while not seen[spot]:
            seen[spot] = True
            loop.append(spot)
            spot = p[spot]
        shift = k % len(loop)
        for j, origin in enumerate(loop):
            row[loop[(j + shift) % len(loop)]] = origin + 1
    print(*row)
    """,
    oracle="""
    n, k = map(int, input().split())
    step = [int(x) - 1 for x in input().split()]
    where = list(range(n))
    while k:
        if k % 2:
            where = [step[w] for w in where]
        step = [step[s] for s in step]
        k //= 2
    print(*[where.index(pos) + 1 for pos in range(n)])
    """,
    wrong=[("prints where each card went, not who is at each position", """
    n, k = map(int, input().split())
    p = [int(x) - 1 for x in input().split()]
    out = [0] * n
    for c in range(n):
        loop, s = [c], p[c]
        while s != c:
            loop.append(s)
            s = p[s]
        out[c] = loop[k % len(loop)] + 1
    print(*out)
    """), ("reduces k by n instead of by the loop length", """
    n, k = map(int, input().split())
    p = [int(x) - 1 for x in input().split()]
    row = list(range(1, n + 1))
    for _ in range(k % n):
        new = [0] * n
        for i in range(n):
            new[p[i]] = row[i]
        row = new
    print(*row)
    """)],
    hints=[
        "Follow one card. After how many shuffles is it back where it started?",
        "With p = 3 1 2 the card at position 1 visits 3, then 2, then 1 again. What happens after 3 shuffles? After 4?",
        "Positions split into closed loops. A card on a loop of length L only cares about k mod L.",
        "One `seen` list to split the positions into loops, and one list for the result.",
        "Collect a loop in travel order. The card starting at loop position j ends at loop position (j + k) mod L. Write its number there.",
        "The key line is `row[loop[(j + shift) % len(loop)]] = origin + 1`, with `shift = k % len(loop)`.",
    ],
    proof="""
    p is a permutation, so its arrows split the positions into disjoint loops. A card on a loop of length L moves one step along the loop per shuffle and is back after L shuffles, so k shuffles act like k mod L steps. The card that starts at loop position j ends at loop position (j + k) mod L.

    Writing the card's number at its final position produces the row by position. Different cards end at different positions, so each entry is written exactly once.
    """,
    complexity="O(n) time and memory. The size of k matters only for the remainder.",
    failure="Answering the inverse question. “Where is card i?” and “Which card is at position i?” are different lists.",
    transfer_q="After how many shuffles is the whole row back in its original order for the first time?",
)


def _gen_span(rng, i):
    if i >= 10:
        return f"1500\n{_row(rng.randint(1, 40) for _ in range(1500))}\n"
    n = rng.randint(1, 10)
    return f"{n}\n{_row(rng.randint(1, 5) for _ in range(n))}\n"


exercise(
    id="B04-E08", slot="guided", title="How far the sign is seen", family="b04-dominance-span", skill="monotonic-stack", level=1380, minutes=24,
    statement="""
    A street has `n` buildings in a row. A sign on top of a building can be read from every roof to the left and right until a **strictly taller** building blocks the view. A building of equal height does not block it. The roof of the blocking building and everything behind it do not count.

    For each building, count the roofs from which its sign can be read, including its own roof.
    """,
    input="First line: `n`. Second line: `n` heights.",
    output="`n` integers in one line, one per building.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ height ≤ 10^9",
    samples=["6\n5 3 4 4 6 1\n", "4\n2 2 2 2\n"],
    tests=["1\n7\n", "5\n1 2 3 4 5\n", "5\n5 4 3 2 1\n", "7\n3 1 3 1 3 1 3\n", "5\n1 1000000000 1 1000000000 1\n", "6\n2 5 5 2 5 1\n"],
    gen=_gen_span, n=11,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    h = data[1:1 + n]
    left = [-1] * n
    right = [n] * n
    waiting = []
    for i, x in enumerate(h):
        while waiting and h[waiting[-1]] < x:
            right[waiting.pop()] = i
        if waiting:
            j = waiting[-1]
            left[i] = left[j] if h[j] == x else j
        waiting.append(i)
    print(*[r - l - 1 for l, r in zip(left, right)])
    """,
    oracle="""
    n = int(input())
    h = list(map(int, input().split()))
    out = []
    for i in range(n):
        l = r = i
        while l > 0 and h[l - 1] <= h[i]:
            l -= 1
        while r < n - 1 and h[r + 1] <= h[i]:
            r += 1
        out.append(r - l + 1)
    print(*out)
    """,
    wrong=[("equal buildings block the view", """
    n = int(input())
    h = list(map(int, input().split()))
    out = []
    for i in range(n):
        l = r = i
        while l > 0 and h[l - 1] < h[i]:
            l -= 1
        while r < n - 1 and h[r + 1] < h[i]:
            r += 1
        out.append(r - l + 1)
    print(*out)
    """), ("looks only to the right", """
    n = int(input())
    h = list(map(int, input().split()))
    right = [n] * n
    st = []
    for i, x in enumerate(h):
        while st and h[st[-1]] < x:
            right[st.pop()] = i
        st.append(i)
    print(*[r - i for i, r in enumerate(right)])
    """), ("takes the equal neighbour on the stack as the left border", """
    n = int(input())
    h = list(map(int, input().split()))
    left, right, st = [-1] * n, [n] * n, []
    for i, x in enumerate(h):
        while st and h[st[-1]] < x:
            right[st.pop()] = i
        if st:
            left[i] = st[-1]
        st.append(i)
    print(*[r - l - 1 for l, r in zip(left, right)])
    """)],
    hints=[
        "For one building, which two positions decide the answer?",
        "Heights 2 2 2 2: every sign is seen from all 4 roofs. If you get 1, 2, 3, 4, equal heights are blocking on one side.",
        "The answer is (first strictly taller on the right) − (last strictly taller on the left) − 1. Use −1 and n when nothing is taller.",
        "A stack of buildings that have not met a taller one yet. Their heights never rise from bottom to top.",
        "Find the right border when a building is popped. For the left border, do a second pass from the right, or read it from the stack before pushing.",
        "Two passes with the same loop are fine: `while waiting and h[waiting[-1]] < x: border[waiting.pop()] = i`. Run it on the row and on the reversed row.",
    ],
    proof="""
    The sign of building i is readable on a contiguous stretch that ends just before the nearest strictly taller building on each side. If those are at l and r, with −1 and n standing for none, the stretch has r − l − 1 roofs.

    A building is popped by the first later building that is strictly taller, so right is correct. When i is about to be pushed, every smaller building has been popped, so the top j is the nearest earlier building with height at least h[i]. If it is strictly taller, it is the border. If it is equally tall, everything between the two is lower, so i shares the left border of j.
    """,
    complexity="O(n) time, because each building is pushed once and popped at most once. O(n) memory.",
    failure="Treating equal heights as a border on one side only. The total then looks almost right and fails on repeated heights.",
    transfer_q="Light now also fades: a sign is readable for at most d roofs in each direction. How do you combine that with the borders?",
)


def _gen_kinds(rng, i):
    if i >= 11:
        return f"1200 6\n{_row(rng.randint(1, 15) for _ in range(1200))}\n"
    n = rng.randint(1, 12)
    return f"{n} {rng.randint(1, 3)}\n{_row(rng.randint(1, 5) for _ in range(n))}\n"


exercise(
    id="B04-E09", slot="debug", title="The playlist that forgets to forget", family="stale-count-debug", skill="variable-window", level=1280, minutes=16,
    statement="""
    A radio host wants the longest run of songs in a row that uses at most `k` different artists. Each song is given by its artist number. The program below keeps a dictionary with the number of songs per artist in the current run.

    It is right on short playlists. On longer ones it reports runs that are too short. Find a small playlist that shows the fault, then repair the program.
    """,
    input="First line: `n k`. Second line: `n` artist numbers.",
    output="The length of the longest run.",
    constraints="1 ≤ k ≤ n ≤ 100,000, 1 ≤ artist ≤ 10^9",
    samples=["6 2\n1 2 1 1 3 3\n"],
    tests=["1 1\n5\n", "5 1\n1 2 2 2 1\n", "6 3\n1 2 3 1 2 3\n", "8 2\n1 2 3 4 4 3 4 3\n", "7 1\n7 7 7 7 7 7 7\n", "9 2\n1 2 3 1 1 2 1 2 1\n"],
    gen=_gen_kinds, n=12,
    starter="""
    n, k = map(int, input().split())
    artist = list(map(int, input().split()))
    count = {}
    left = best = 0
    for right in range(n):
        a = artist[right]
        count[a] = count.get(a, 0) + 1
        while len(count) > k and left < right:
            count[artist[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    print(best)
    """,
    solution="""
    n, k = map(int, input().split())
    artist = list(map(int, input().split()))
    count = {}
    left = best = 0
    for right in range(n):
        a = artist[right]
        count[a] = count.get(a, 0) + 1
        while len(count) > k:
            gone = artist[left]
            count[gone] -= 1
            if count[gone] == 0:
                del count[gone]
            left += 1
        best = max(best, right - left + 1)
    print(best)
    """,
    oracle="""
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    best = 0
    for i in range(n):
        heard = set()
        for j in range(i, n):
            heard.add(a[j])
            if len(heard) > k:
                break
            best = max(best, j - i + 1)
    print(best)
    """,
    wrong=[("removes the artist although more songs of theirs remain", """
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    inside = set()
    left = best = 0
    for right in range(n):
        inside.add(a[right])
        while len(inside) > k:
            inside.discard(a[left])
            left += 1
        best = max(best, right - left + 1)
    print(best)
    """)],
    hints=[
        "What is `len(count)` supposed to mean at every moment? Is it still true after the left side has moved?",
        "Try k = 1 with the artists 1 2 2 2. Print the dictionary after every song.",
        "The dictionary should contain exactly the artists in the current run, each with a count of at least 1.",
        "The dictionary is the right choice. A set cannot tell whether another song by the same artist is still inside.",
        "After lowering a count, check whether it has reached zero. If so, that artist is no longer in the run.",
        "Add two lines after the subtraction: `if count[gone] == 0:` and the matching `del`.",
    ],
    proof="""
    With the repair, the dictionary holds exactly the artists in the run from left to right with their counts, so len(count) is the number of different artists. Adding songs never lowers that number, so a start that breaks the limit can be dropped for good. After shrinking, the run is the longest one ending at right, and the maximum over all ends is reported.

    In the broken version, artists with count 0 still take up a place. The limit is then hit too early and runs are cut short.
    """,
    complexity="O(n) expected time, because each song enters and leaves once. O(k) dictionary entries.",
    failure="Removing the artist whenever one of their songs leaves. If another song by the same artist is still inside, the count of artists becomes too small.",
    transfer_q="The host wants runs with *exactly* k different artists and asks how many such runs exist. Why is one window not enough?",
)


def _gen_last(rng, i):
    n = rng.randint(1, 9)
    a = sorted(rng.randint(1, 12) for _ in range(n))
    return f"{n} {rng.randint(0, 13)}\n{_row(a)}\n"


exercise(
    id="B04-E10", slot="debug", title="The search that never comes home", family="last-at-most-debug", skill="binary-search", level=1300, minutes=16,
    statement="""
    A shop lists its prices in nondecreasing order. With `x` coins, how many of the listed items could you afford if you bought only one? That is the number of prices that are at most `x`.

    The program below looks for the last affordable price. For some inputs it runs forever. For others it claims that one item is affordable when none is. Find an input for each symptom, then repair both faults.
    """,
    input="First line: `n x`. Second line: `n` prices in nondecreasing order.",
    output="The number of prices that are at most `x`.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ x ≤ 10^9, 1 ≤ price ≤ 10^9",
    samples=["1 5\n5\n"],
    tests=["1 4\n5\n", "2 5\n3 9\n", "2 9\n3 9\n", "3 1\n2 3 4\n", "5 4\n4 4 4 4 4\n", "6 7\n1 3 5 7 9 11\n", "4 100\n1 2 3 4\n"],
    gen=_gen_last, n=12,
    starter="""
    n, x = map(int, input().split())
    price = list(map(int, input().split()))
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if price[mid] <= x:
            lo = mid
        else:
            hi = mid - 1
    print(lo + 1)
    """,
    solution="""
    n, x = map(int, input().split())
    price = list(map(int, input().split()))
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if price[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    print(lo)
    """,
    oracle="""
    n, x = map(int, input().split())
    print(sum(p <= x for p in map(int, input().split())))
    """,
    wrong=[("rounds up, but still cannot answer “none”", """
    n, x = map(int, input().split())
    price = list(map(int, input().split()))
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if price[mid] <= x:
            lo = mid
        else:
            hi = mid - 1
    print(lo + 1)
    """), ("escapes the endless loop by skipping a candidate", """
    n, x = map(int, input().split())
    price = list(map(int, input().split()))
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if price[mid] <= x:
            lo = mid + 1
        else:
            hi = mid - 1
    print(lo + 1 if price[lo] <= x else 0)
    """)],
    hints=[
        "There are two separate faults. Write down one input that hangs and one that gives a wrong number.",
        "Two prices, 3 and 9, with x = 5. Follow lo, hi and mid by hand for three turns.",
        "Each turn must make the range smaller. With two positions left, what is mid? What does `lo = mid` change?",
        "No new structure. You need borders that can also express “no price is affordable”.",
        "Search for the first price *above* x in the half-open range 0 to n. Its position equals the number of affordable prices.",
        "If `price[mid] <= x`, then mid is not the first price above x, so `lo = mid + 1`. Otherwise `hi = mid`. Print `lo`.",
    ],
    proof="""
    Prices are sorted, so “price above x” is a no for a first part of the list and a yes afterwards. The repaired loop keeps every position before lo at most x and every position from hi on above x. Since lo ≤ mid < hi, both updates shrink the range, so the loop ends. Then lo is the number of prices at most x, including 0 when even the first price is too high.

    The original with lo = mid stays on the same range when hi = lo + 1 and price[lo] ≤ x, which explains the endless loop.
    """,
    complexity="O(n) to read the prices, O(log n) for the search.",
    failure="Fixing only the hang by rounding up. The program still prints 1 when nothing is affordable.",
    transfer_q="If you want to keep `lo = mid`, how must mid be rounded, and why does that end the loop?",
)


def _gen_signed(rng, i):
    n = rng.randint(3, 8) if i < 11 else 400
    a = [rng.randint(-9, 12) if i % 3 else rng.randint(-30, 40) for _ in range(n)]
    if i % 2:
        first = rng.randint(0, n // 2)
        t = sum(a[first:rng.randint(first + 2, n)])
    else:
        t = rng.randint(-20, 30)
    return f"{n} {t}\n{_row(a)}\n"


exercise(
    id="B04-E11", slot="contrast", title="The ledger that lost a match", family="signed-window-contrast", skill="variable-window", level=1300, minutes=18,
    statement="""
    A ledger lists the daily result of a small shop. Positive numbers are profits, negative numbers are losses. An auditor asks: is there a run of one or more days in a row whose results add up to exactly `t`?

    The flawed program below was tested on shops that never lose money. Supply one legal ledger for which it prints the wrong word. Then write a version that is right for every legal ledger.
    """,
    input="First line: `n t`. Second line: `n` integers.",
    output="`YES` or `NO`.",
    constraints="1 ≤ n ≤ 1000, −10^6 ≤ result ≤ 10^6, −10^9 ≤ t ≤ 10^9",
    samples=["5 8\n1 1 5 3 9\n", "3 6\n2 2 7\n"],
    tests=["1 0\n0\n", "1 0\n3\n", "4 -5\n1 -2 -3 4\n", "3 0\n5 -5 1\n", "4 3\n4 -6 5 9\n", "5 10\n2 3 -1 6 7\n", "3 -4\n-1 -2 -3\n", "5 12\n20 -9 1 40 7\n", "4 9\n10 4 -5 30\n", "6 1\n8 -3 -4 9 9 9\n"],
    gen=_gen_signed, n=12,
    flawed="""
    n, t = map(int, input().split())
    day = list(map(int, input().split()))
    left = total = 0
    answer = "NO"
    for right in range(n):
        total += day[right]
        while left < right and total > t:
            total -= day[left]
            left += 1
        if total == t:
            answer = "YES"
    print(answer)
    """,
    valid="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    ok = len(data) >= 3
    if ok:
        n, t = data[:2]
        a = data[2:]
        ok = 1 <= n <= 1000 and len(a) == n and abs(t) <= 10**9 and all(abs(x) <= 10**6 for x in a)
    print("valid" if ok else "invalid: need n results within the limits")
    """,
    solution="""
    n, t = map(int, input().split())
    day = list(map(int, input().split()))
    answer = "NO"
    for first in range(n):
        total = 0
        for last in range(first, n):
            total += day[last]
            if total == t:
                answer = "YES"
                break
        if answer == "YES":
            break
    print(answer)
    """,
    oracle="""
    from itertools import accumulate
    n, t = map(int, input().split())
    earlier, hit = {0}, False
    for p in accumulate(map(int, input().split())):
        hit = hit or (p - t) in earlier
        earlier.add(p)
    print("YES" if hit else "NO")
    """,
    wrong=[("the same window, now shrinking on absolute values", """
    n, t = map(int, input().split())
    a = list(map(int, input().split()))
    left = total = 0
    ans = "NO"
    for right in range(n):
        total += a[right]
        while left < right and abs(total) > abs(t):
            total -= a[left]
            left += 1
        if total == t:
            ans = "YES"
    print(ans)
    """), ("sorts the days to make the window safe", """
    n, t = map(int, input().split())
    a = sorted(map(int, input().split()))
    left = total = 0
    ans = "NO"
    for right in range(n):
        total += a[right]
        while left < right and total > t:
            total -= a[left]
            left += 1
        if total == t:
            ans = "YES"
    print(ans)
    """)],
    hints=[
        "Read the `while` line. What does it assume about days that have not been read yet?",
        "Three days are enough. The first one should push the total above t, and a later one should bring it back.",
        "Dropping the first day is safe only if every longer run with that day is also too large. When is that false?",
        "With n ≤ 1000 you can afford to try every first day and keep a running total. That is about 500,000 additions.",
        "For each first day, add days one by one and compare with t each time. Never stop early because the total is too large.",
        "The inner loop is `for last in range(first, n): total += day[last]`, followed by a comparison with t.",
    ],
    proof="""
    Every run of days is given by a first and a last day. The two loops visit each such pair and maintain its exact sum, so YES is printed exactly when some run sums to t. No assumption about signs is used.

    The flawed program removes a first day as soon as the total exceeds t. That is valid only if later days cannot lower the total. A loss after a big profit breaks this, and the removed day may be the start of the only match.
    """,
    complexity="O(n²) time, about 500,000 additions for n = 1000, and O(1) extra memory.",
    failure="Repairing the shrinking rule with another comparison. No rule that looks only at the current total can know about later losses.",
    transfer_q="With n = 200,000 the double loop is too slow. Which information about earlier running totals would you want to store?",
)


def _gen_mountain(rng, i):
    up = rng.randint(0, 6)
    down = rng.randint(0, 9)
    peak = rng.randint(max(up, down) + 1, max(up, down) + 12)
    left = sorted(rng.sample(range(0, peak), up))
    right = sorted(rng.sample(range(0, peak), down), reverse=True)
    h = left + [peak] + right
    return f"{len(h)} {rng.randint(0, peak + 1)}\n{_row(h)}\n"


exercise(
    id="B04-E12", slot="contrast", title="Halving a mountain", family="mountain-first-reach", skill="binary-search", level=1340, minutes=20,
    statement="""
    A trail profile rises strictly to one peak and then falls strictly. Either side may be missing, so the peak can be the first or the last point. A hiker asks for the first point with a height of at least `x`.

    The flawed program below uses halving on the whole trail. Supply one legal trail where its answer is wrong. Then write a correct version. A scan is accepted, but try to keep the halving idea alive.
    """,
    input="First line: `n x`. Second line: `n` heights.",
    output="The position of the first point with height at least `x`, counted from 1, or 0 if there is none.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ x, height ≤ 10^9, heights rise strictly to a single peak and then fall strictly",
    samples=["6 7\n1 3 5 8 9 4\n", "4 10\n2 5 7 6\n"],
    tests=["1 3\n3\n", "1 4\n3\n", "7 4\n1 5 4 3 2 1 0\n", "5 9\n9 7 5 3 1\n", "5 2\n9 7 5 3 1\n", "6 6\n1 2 3 4 5 6\n", "8 6\n0 7 6 5 4 3 2 1\n"],
    gen=_gen_mountain, n=13,
    flawed="""
    n, x = map(int, input().split())
    h = list(map(int, input().split()))
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if h[mid] >= x:
            hi = mid
        else:
            lo = mid + 1
    print(lo + 1 if lo < n else 0)
    """,
    valid="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    ok = len(data) >= 3
    if ok:
        n, x = data[:2]
        h = data[2:]
        ok = 1 <= n <= 200000 and len(h) == n and 0 <= x <= 10**9 and all(0 <= v <= 10**9 for v in h)
        if ok:
            top = h.index(max(h))
            ok = all(h[i] < h[i + 1] for i in range(top)) and all(h[i] > h[i + 1] for i in range(top, n - 1))
    print("valid" if ok else "invalid: heights must rise strictly to one peak, then fall strictly")
    """,
    solution="""
    n, x = map(int, input().split())
    h = list(map(int, input().split()))

    def first_true(lo, hi, test):
        while lo < hi:
            mid = (lo + hi) // 2
            if test(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo

    peak = first_true(0, n - 1, lambda i: h[i] > h[i + 1])
    if h[peak] < x:
        print(0)
    else:
        print(first_true(0, peak, lambda i: h[i] >= x) + 1)
    """,
    oracle="""
    n, x = map(int, input().split())
    for i, v in enumerate(map(int, input().split()), 1):
        if v >= x:
            print(i)
            break
    else:
        print(0)
    """,
    wrong=[("finds the peak but forgets that it may be too low", """
    n, x = map(int, input().split())
    h = list(map(int, input().split()))
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if h[mid] > h[mid + 1]:
            hi = mid
        else:
            lo = mid + 1
    peak, lo, hi = lo, 0, lo
    while lo < hi:
        mid = (lo + hi) // 2
        if h[mid] >= x:
            hi = mid
        else:
            lo = mid + 1
    print(lo + 1)
    """), ("reports the last point that is high enough, not the first", """
    n, x = map(int, input().split())
    h = list(map(int, input().split()))
    peak = h.index(max(h))
    if h[peak] < x:
        print(0)
    else:
        last = peak
        while last + 1 < n and h[last + 1] >= x:
            last += 1
        print(last + 1)
    """)],
    hints=[
        "Write the answers to “height at least x?” along the whole trail. How often do they change?",
        "Put the peak near the start and let the trail fall for a long time. What does the middle point say?",
        "On the rising side alone, the answers go no, no, yes, yes. The first yes of the whole trail is always on that side.",
        "No new structure. Two searches, each on a range where its own question is monotone.",
        "Search 1: the first point that is higher than its right neighbour. That is the peak. Search 2: the first point with height at least x from the start up to the peak.",
        "For the peak use the test `h[i] > h[i + 1]` on the range 0 to n − 1. If `h[peak] < x`, print 0 before the second search.",
    ],
    proof="""
    Along the trail, “h[i] > h[i + 1]” is a no before the peak and a yes from the peak on, so halving finds the peak. If the peak is below x, no point reaches x. Otherwise the first point at x or above is not after the peak, because the peak itself qualifies. On the rising side the heights increase, so “at least x” switches once from no to yes and the second search is valid.

    On the whole trail the answers can go no, yes, no. A no in the middle then discards a left half that contains the answer.
    """,
    complexity="O(n) to read the input, then O(log n) comparisons. A scan would need O(n) comparisons.",
    failure="Trusting halving because the data looks orderly. The question, not the data, has to switch exactly once.",
    transfer_q="The hiker now wants the *last* point with height at least x. Which side do you search, and with which test?",
)

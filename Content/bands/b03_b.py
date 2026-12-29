"""Band B03 (1000-1199), practice exercises E01-E12."""
from authoring import exercise


def gen_badges(rng, i):
    n = rng.randint(1, 12)
    pool = [rng.randint(1, 10**9) for _ in range(rng.randint(1, 4))]
    return f"{n}\n{' '.join(str(rng.choice(pool)) for _ in range(n))}\n"


def _many_badges():
    import random
    rng = random.Random(31)
    pool = [rng.randint(10**8, 10**9) for _ in range(400)]
    a = [rng.choice(pool) for _ in range(1800)]
    return f"{len(a)}\n{' '.join(map(str, a))}\n"


exercise(
    id="B03-E01", slot="guided", title="First to the top", family="first-to-peak", skill="frequency-map", level=1020, minutes=15,
    statement="""
    A gym logs a badge number each time somebody enters. At the end of the month the most frequent visitor gets a prize. If several people have the same highest number of visits, the prize goes to the one who **reached** that number first.

    You are given the log in order of time. Print the badge number of the winner.
    """,
    input="First line: `n`. Second line: `n` badge numbers in order of entry.", output="The winning badge number.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ badge number ≤ 10^9",
    samples=["7\n5 9 9 5 5 9 2\n"],
    tests=["1\n1000000000\n", "3\n3 2 1\n", "4\n8 7 7 8\n", "6\n1 2 1 2 2 1\n", "5\n4 4 4 4 4\n", _many_badges()],
    gen=gen_badges, n=12,
    solution=r"""
    n = int(input())
    count = {}
    winner = 0
    most = 0
    for badge in map(int, input().split()):
        count[badge] = count.get(badge, 0) + 1
        if count[badge] > most:
            most = count[badge]
            winner = badge
    print(winner)
    """,
    oracle=r"""
    n = int(input())
    log = input().split()
    peak = max(log.count(b) for b in set(log))
    finish = {}
    for b in set(log):
        if log.count(b) == peak:
            finish[[i for i, x in enumerate(log) if x == b][-1]] = b
    print(finish[min(finish)])
    """,
    wrong=[("gives the prize to the one who entered first", r"""
    n = int(input())
    count = {}
    for badge in map(int, input().split()):
        count[badge] = count.get(badge, 0) + 1
    print(max(count, key=count.get))
    """), ("lets the last one who draws level win", r"""
    n = int(input())
    count = {}
    winner = most = 0
    for badge in map(int, input().split()):
        count[badge] = count.get(badge, 0) + 1
        if count[badge] >= most:
            most = count[badge]
            winner = badge
    print(winner)
    """), ("takes the smallest badge number in a tie", r"""
    n = int(input())
    count = {}
    for badge in map(int, input().split()):
        count[badge] = count.get(badge, 0) + 1
    print(min(count, key=lambda b: (-count[b], b)))
    """)],
    hints=[
        "Two people have the same number of visits at the end. Whose last visit was earlier? That is the one who reached the number first.",
        "Log 8 7 7 8: both have two visits. Badge 7 reached two at the third entry, badge 8 at the fourth. So 7 wins, although 8 came first.",
        "While reading, keep the leader: the badge that was first to reach the highest count so far.",
        "A map from badge number to count. Badge numbers go up to 10^9, so a list of counters is out of the question.",
        "For each entry, raise the count of this badge. If the new count is strictly larger than the best count so far, this badge becomes the leader.",
        "After `count[badge] = count.get(badge, 0) + 1` comes one comparison with `most`. Is it `>` or `>=`?",
    ],
    proof="Let M be the highest count at the end. The best count rises by one at a time and changes only when some badge reaches a new highest value. It becomes M at the moment the first badge gets its M-th visit, and that badge becomes leader. Nobody exceeds M later, and equal counts do not replace the leader. So the leader is the right winner.",
    complexity="O(n) on average and one map entry per different badge. Direct: count the whole log again for each of d badges, n·d steps. For 500 entries nobody notices, for 200,000 entries with many different badges it takes minutes.",
    failure="Counting first and then taking the maximum of the map. Python returns the badge that was *inserted* first, which is the one that entered first, not the one that reached the count first.",
    transfer_q="The prize now goes to the person whose count was the highest for the longest time. What would you have to record in addition?",
    cpp=r"""
    #include <iostream>
    #include <unordered_map>

    int main() {
        int n;
        if (!(std::cin >> n)) return 1;
        std::unordered_map<int, int> count;
        count.reserve(static_cast<std::size_t>(n));
        int winner = 0, most = 0;
        for (int i = 0; i < n; ++i) {
            int badge;
            std::cin >> badge;
            int visits = ++count[badge];  // a new key starts at 0
            if (visits > most) {
                most = visits;
                winner = badge;
            }
        }
        std::cout << winner << '\n';
    }
    """,
    rust=r"""
    use std::collections::HashMap;
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let badges = text
            .split_ascii_whitespace()
            .skip(1)
            .map(|w| w.parse::<u32>().expect("badge number"));

        let mut count: HashMap<u32, u32> = HashMap::new();
        let (mut winner, mut most) = (0_u32, 0_u32);
        for badge in badges {
            let visits = count.entry(badge).or_insert(0);
            *visits += 1;
            if *visits > most {
                most = *visits;
                winner = badge;
            }
        }
        println!("{winner}");
    }
    """,
)


def gen_passes(rng, i):
    pick = lambda k: [rng.randint(1, 9) for _ in range(k)]
    a, b, c = pick(rng.randint(0, 7)), pick(rng.randint(0, 4)), pick(rng.randint(1, 9))
    return f"{len(a)} {len(b)} {len(c)}\n" + "".join(" ".join(map(str, x)) + "\n" for x in (a, b, c))


exercise(
    id="B03-E02", slot="guided", title="The door list", family="revoked-passes", skill="set-membership", level=1010, minutes=15,
    statement="""
    A concert hall has issued passes. Later some pass numbers were blocked. The list of blocked numbers was typed by hand, so it may contain numbers that were never issued, and both lists may contain a number twice.

    At the entrance people show their passes one after another. Somebody gets `in` if the pass was issued, is not blocked and has not been used to get in before. Otherwise the answer is `out`. Print the answer for each person.
    """,
    input="First line: `a`, `b` and `q`. Then three lines: `a` issued numbers, `b` blocked numbers, and `q` shown numbers. A line is empty if its count is 0.",
    output="`q` lines with `in` or `out`.", constraints="0 ≤ a, b ≤ 100,000, 1 ≤ q ≤ 100,000, 1 ≤ pass number ≤ 10^9",
    samples=["4 2 6\n10 20 30 40\n20 99\n10 20 10 50 40 30\n"],
    tests=["0 0 2\n\n\n5 5\n", "1 1 1\n5\n5\n5\n", "3 0 4\n1 1 2\n\n1 1 2 2\n", "2 3 2\n1 2\n2 2 7\n2 1\n", "1 0 1\n1000000000\n\n1000000000\n", "2 1 3\n1 2\n3\n3 1 2\n"],
    gen=gen_passes, n=12,
    solution=r"""
    import sys
    data = sys.stdin.read().split()
    a, b, q = map(int, data[:3])
    issued = data[3:3 + a]
    blocked = data[3 + a:3 + a + b]
    shown = data[3 + a + b:]

    open_passes = set(issued) - set(blocked)
    for number in shown:
        if number in open_passes:
            print("in")
            open_passes.remove(number)
        else:
            print("out")
    """,
    oracle=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    a, b, q = data[:3]
    issued, blocked, shown = data[3:3 + a], data[3 + a:3 + a + b], data[3 + a + b:]
    for j in range(q):
        x = shown[j]
        ok = x in issued and x not in blocked and x not in shown[:j]
        print("in" if ok else "out")
    """,
    wrong=[("lets the same pass in again", r"""
    import sys
    d = sys.stdin.read().split()
    a, b, q = map(int, d[:3])
    good = set(d[3:3 + a]) - set(d[3 + a:3 + a + b])
    for x in d[3 + a + b:]:
        print("in" if x in good else "out")
    """), ("crashes when a blocked number was never issued", r"""
    import sys
    d = sys.stdin.read().split()
    a, b, q = map(int, d[:3])
    good = set(d[3:3 + a])
    for x in d[3 + a:3 + a + b]:
        good.remove(x)
    for x in d[3 + a + b:]:
        if x in good:
            print("in")
            good.remove(x)
        else:
            print("out")
    """), ("keeps a list, so a number issued twice opens the door twice", r"""
    import sys
    d = sys.stdin.read().split()
    a, b, q = map(int, d[:3])
    blocked = d[3 + a:3 + a + b]
    good = [x for x in d[3:3 + a] if x not in blocked]
    for x in d[3 + a + b:]:
        if x in good:
            print("in")
            good.remove(x)
        else:
            print("out")
    """)],
    hints=[
        "Three conditions decide about one person. Which of them never change during the evening, and which does?",
        "Issued 10 20 30 40, blocked 20 99. The passes 10, 30 and 40 are open. When 10 gets in, only 30 and 40 are left.",
        "At any moment, keep exactly the numbers that would be let in right now.",
        "A set fits: you ask only “is it inside?”, and doubles in the lists must not count twice.",
        "Put the issued numbers into a set and take out the blocked ones. For each person: if the number is in the set, print `in` and take it out. Otherwise print `out`.",
        "The difference `set(issued) - set(blocked)` ignores numbers that were never issued. `remove` would raise an error for them, `discard` would not.",
    ],
    proof="Before the first person the set holds the issued numbers that are not blocked. A person gets in exactly when the number is in the set. Afterwards it is removed, so later uses are refused. By induction the set always holds the numbers that are issued, not blocked and not yet used, which is the rule in the statement.",
    complexity="O(a + b + q) on average, O(a + b) memory. Direct: search the three lists for each person, about q·(a + b) steps. For a small club with 50 passes that is fine, for 100,000 passes and people it is 2 · 10^10.",
    failure="Testing `issued` and `blocked` but forgetting that a pass is used up. Another classic is the crash when a blocked number was never issued.",
    transfer_q="A person can now also leave and give the pass to a friend outside. How does the set change when somebody leaves?",
)


def gen_songs(rng, i):
    n = rng.randint(1, 8)
    return f"{n} {rng.randint(1, 25)}\n{' '.join(str(rng.randint(1, 9)) for _ in range(n))}\n"


def _many_songs():
    import random
    rng = random.Random(8)
    return f"300 20000\n{' '.join(str(rng.randint(60, 400)) for _ in range(300))}\n"


exercise(
    id="B03-E03", slot="guided", title="Songs before the bus", family="fill-time-with-gaps", skill="greedy-choice", level=1040, minutes=16,
    statement="""
    The bus leaves in `t` seconds. You want to hear as many complete songs as possible before that. You know the length of each of your `n` songs, and you may choose any of them in any order, each at most once.

    Your old player needs exactly 1 second of silence **between** two songs. There is no pause before the first song or after the last. A song that ends exactly when the bus leaves still counts. How many songs can you hear?
    """,
    input="First line: `n` and `t`. Second line: `n` lengths in seconds.", output="The largest number of complete songs.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ t ≤ 10^9, 1 ≤ length ≤ 10^6",
    samples=["4 10\n6 3 5 9\n", "3 10\n3 3 3\n"],
    tests=["1 5\n5\n", "1 5\n6\n", "3 11\n3 3 3\n", "2 4\n2 2\n", "2 5\n2 2\n", "5 1000000000\n1 1 1 1 1\n", _many_songs()],
    gen=gen_songs, n=13,
    solution=r"""
    n, t = map(int, input().split())
    heard = 0
    used = 0
    for length in sorted(map(int, input().split())):
        pause = 1 if heard > 0 else 0
        if used + pause + length > t:
            break
        used += pause + length
        heard += 1
    print(heard)
    """,
    oracle=r"""
    n, t = map(int, input().split())
    songs = list(map(int, input().split()))
    INF = float("inf")
    # least[k] = smallest total length of any k songs, built without sorting
    least = [0] + [INF] * n
    for s in songs:
        for k in range(n, 0, -1):
            if least[k - 1] + s < least[k]:
                least[k] = least[k - 1] + s
    print(max(k for k in range(n + 1) if k == 0 or least[k] + k - 1 <= t))
    """,
    wrong=[("plays the songs in the given order", r"""
    n, t = map(int, input().split())
    heard = used = 0
    for s in map(int, input().split()):
        gap = 1 if heard else 0
        if used + gap + s <= t:
            used += gap + s
            heard += 1
    print(heard)
    """), ("adds a pause after every song, even the last", r"""
    n, t = map(int, input().split())
    heard = used = 0
    for s in sorted(map(int, input().split())):
        if used + s + 1 > t:
            break
        used += s + 1
        heard += 1
    print(heard)
    """), ("forgets the pauses", r"""
    n, t = map(int, input().split())
    heard = used = 0
    for s in sorted(map(int, input().split())):
        if used + s > t:
            break
        used += s
        heard += 1
    print(heard)
    """)],
    hints=[
        "You count songs, not seconds. Which song costs you the least for one more point?",
        "Songs of 6, 3, 5 and 9 seconds, t = 10. Playing 3 and 5 takes 3 + 1 + 5 = 9 seconds. Adding a third song would need at least 7 more. So the answer is 2.",
        "Among all choices of k songs, the k shortest need the least time. The number of pauses is k − 1 for every choice.",
        "A sorted list, the seconds used so far and the number of songs heard.",
        "Sort from short to long. For each song add a pause if it is not the first. If it still fits, take it, otherwise stop.",
        "The time a further song costs is `length + 1`, but for the first one just `length`. Test `used + pause + length > t` before you take it.",
    ],
    proof="For a fixed number k of songs, every choice has k − 1 pauses, so only the total length matters. If a choice omits a shorter song and contains a longer one, exchanging them does not increase the time. So the k shortest songs need the least time, and k is possible exactly when they fit. The loop finds the largest such k, since the needed time grows with k.",
    complexity="O(n log n) for sorting. Direct: try all 2ⁿ choices, fine up to about 20 songs and a good test for the rule. For 200,000 songs only the argument helps.",
    failure="Charging the pause for the first or the last song. With three songs of 3 seconds and t = 11, everything fits exactly.",
    transfer_q="The pause is now as long as the song that has just ended. Does the order in which you play the chosen songs matter now?",
)


def gen_ropes(rng, i):
    g = rng.choice((1, 2, 6, 12, 30, 36, 49, 60))
    n = rng.randint(1, 5)
    return f"{n} {rng.randint(1, 40)}\n{' '.join(str(g * rng.randint(1, 9)) for _ in range(n))}\n"


exercise(
    id="B03-E04", slot="guided", title="Ropes with no waste", family="equal-pieces-limit", skill="gcd-divisibility", level=1100, minutes=20,
    statement="""
    A climbing club has `n` ropes. All of them must be cut into pieces of **one common** whole-number length, without any waste. The storage box holds only pieces of length at most `L`.

    The pieces should be as long as possible. Print the length of a piece and the total number of pieces.
    """,
    input="First line: `n` and `L`. Second line: `n` rope lengths.", output="Two integers: the length of a piece and the number of pieces.",
    constraints="1 ≤ n ≤ 100,000, 1 ≤ L ≤ 10^9, 1 ≤ length ≤ 10^9",
    samples=["3 10\n24 36 60\n", "2 100\n24 36\n"],
    tests=["1 1\n7\n", "1 7\n7\n", "2 5\n7 14\n", "1 999999999\n1000000000\n", "2 40000\n1000000000 500000000\n", "3 1000000000\n999999937 999999937 999999937\n", "1 30\n49\n", "2 35\n36 72\n"],
    gen=gen_ropes, n=12,
    solution=r"""
    from math import gcd

    n, limit = map(int, input().split())
    ropes = list(map(int, input().split()))
    common = 0
    for rope in ropes:
        common = gcd(common, rope)

    best = 1
    d = 1
    while d * d <= common:
        if common % d == 0:
            for candidate in (d, common // d):
                if best < candidate <= limit:
                    best = candidate
        d += 1
    print(best, sum(rope // best for rope in ropes))
    """,
    oracle=r"""
    n, limit = map(int, input().split())
    ropes = list(map(int, input().split()))
    # all divisors of the first rope from its prime factors, then keep those that fit every rope
    rest, p, divisors = ropes[0], 2, [1]
    while p * p <= rest:
        power, new = 1, list(divisors)
        while rest % p == 0:
            rest //= p
            power *= p
            new += [d * power for d in divisors]
        divisors = new
        p += 1
    if rest > 1:
        divisors += [d * rest for d in divisors]
    length = max(d for d in divisors if d <= limit and all(r % d == 0 for r in ropes))
    print(length, sum(ropes) // length)
    """,
    wrong=[("cuts at the limit even if that leaves waste", r"""
    from math import gcd
    n, limit = map(int, input().split())
    ropes = list(map(int, input().split()))
    g = 0
    for r in ropes:
        g = gcd(g, r)
    d = min(g, limit)
    print(d, sum(r // d for r in ropes))
    """), ("looks only at divisors up to the square root", r"""
    from math import gcd
    n, limit = map(int, input().split())
    ropes = list(map(int, input().split()))
    g = 0
    for r in ropes:
        g = gcd(g, r)
    best = 1
    d = 1
    while d * d <= g:
        if g % d == 0 and d <= limit:
            best = d
        d += 1
    print(best, sum(r // best for r in ropes))
    """), ("tests lengths downwards from the limit, one by one", r"""
    n, limit = map(int, input().split())
    ropes = list(map(int, input().split()))
    d = min(limit, min(ropes))
    while any(r % d for r in ropes):
        d -= 1
    print(d, sum(r // d for r in ropes))
    """)],
    hints=[
        "Forget the box for a moment. Which lengths cut all ropes without waste?",
        "Ropes 24, 36, 60: lengths 1, 2, 3, 4, 6 and 12 work. With L = 10 the best is 6, which gives 4 + 6 + 10 = 20 pieces.",
        "A length divides all ropes exactly when it divides their greatest common divisor.",
        "One number is enough for all ropes: their gcd. Its divisors come in pairs d and gcd / d.",
        "Compute the gcd of all ropes. Go through d = 1, 2, 3, … up to the square root of it. If d divides it, both d and the partner are candidates. Keep the largest one that is at most L.",
        "For `common = 12` and `d = 2` the partner is 6. Test both with `best < candidate <= limit`.",
    ],
    proof="A length without waste divides every rope, so it divides their gcd g. Conversely every divisor of g divides each rope. So the candidates are exactly the divisors of g that are at most L. Each divisor pair d · (g/d) = g has a member that is at most √g, so the loop meets every pair and keeps the largest allowed divisor. Length 1 is always possible.",
    complexity="O(n log V + √g) with V the largest rope: at most 31,623 trial divisions. Direct: test each length from L downwards against all ropes. That is fine for lengths of a few thousand and far too slow when L is near 10^9.",
    failure="Taking min(gcd, L). For gcd 12 and L = 10 the length 10 does not divide the ropes.",
    transfer_q="One rope may now be left out completely. How would you find the longest piece for each choice of the omitted rope?",
)


def gen_ranges(rng, i):
    n, q = rng.randint(1, 8), rng.randint(1, 6)
    top = 9 if i < 9 else 10**9
    rows = []
    for _ in range(q):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)}")
    return f"{n} {q}\n{' '.join(str(rng.randint(-top, top)) for _ in range(n))}\n" + "\n".join(rows) + "\n"


def _many_ranges():
    import random
    rng = random.Random(5)
    n, q = 1500, 1200
    rows = []
    for _ in range(q):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)}")
    return f"{n} {q}\n{' '.join(str(rng.randint(-10**9, 10**9)) for _ in range(n))}\n" + "\n".join(rows) + "\n"


exercise(
    id="B03-E05", slot="guided", title="The energy ledger", family="range-totals", skill="prefix-sums", level=1030, minutes=15,
    statement="""
    A house with solar panels writes one number per hour: the energy produced minus the energy used. The number is negative when the house needs more than it produces.

    The owner asks `q` questions of the form “what was the balance from hour `l` to hour `r`, both included?” Answer each of them.
    """,
    input="First line: `n` and `q`. Second line: `n` integers, one per hour. Then `q` lines with `l` and `r`.", output="`q` lines, one balance per question.",
    constraints="1 ≤ n, q ≤ 200,000, 1 ≤ l ≤ r ≤ n, −10^9 ≤ value ≤ 10^9",
    samples=["5 3\n4 -1 6 2 -5\n2 4\n1 5\n3 3\n"],
    tests=["1 1\n-7\n1 1\n", "3 2\n0 0 0\n1 3\n2 2\n", "4 4\n1000000000 1000000000 1000000000 1000000000\n1 4\n2 4\n1 1\n4 4\n",
           "3 1\n-1000000000 -1000000000 -1000000000\n1 3\n", _many_ranges()],
    gen=gen_ranges, n=11,
    solution=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[0], data[1]
    total = [0]
    for value in data[2:2 + n]:
        total.append(total[-1] + value)
    answers = []
    for i in range(2 + n, 2 + n + 2 * q, 2):
        l, r = data[i], data[i + 1]
        answers.append(total[r] - total[l - 1])
    print("\n".join(map(str, answers)))
    """,
    oracle=r"""
    n, q = map(int, input().split())
    hours = list(map(int, input().split()))
    for _ in range(q):
        l, r = map(int, input().split())
        print(sum(hours[h - 1] for h in range(l, r + 1)))
    """,
    wrong=[("leaves out the first hour of the range", r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    t = [0]
    for v in a:
        t.append(t[-1] + v)
    for _ in range(q):
        l, r = map(int, input().split())
        print(t[r] - t[l])
    """), ("has no leading zero, so ranges from hour 1 are wrong", r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    t = []
    s = 0
    for v in a:
        s += v
        t.append(s)
    for _ in range(q):
        l, r = map(int, input().split())
        print(t[r - 1] - t[l - 2])
    """), ("keeps the totals in 32 bits", r"""
    def i32(x):
        return (x + 2**31) % 2**32 - 2**31
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    t = [0]
    for v in a:
        t.append(i32(t[-1] + v))
    for _ in range(q):
        l, r = map(int, input().split())
        print(i32(t[r] - t[l - 1]))
    """)],
    hints=[
        "Two questions often cover many of the same hours. What could you compute once and use for both?",
        "Values 4 −1 6 2 −5. The totals after 0 to 5 hours are 0, 4, 3, 9, 11, 6. Hours 2 to 4: 11 − 4 = 7.",
        "Let total[i] be the sum of the first i hours. Then the range l…r is what total[r] has more than total[l − 1].",
        "One list with n + 1 entries. The first is 0, for no hours at all.",
        "Build the totals in one pass. For each question do two lookups and one subtraction.",
        "Start with `total = [0]` and append `total[-1] + value`. Check your border with a range of length one: l = r = 3 must give the value of hour 3.",
    ],
    proof="By construction total[i] is the sum of hours 1…i. The set of hours 1…r is the union of 1…l − 1 and l…r, which do not overlap. So total[r] − total[l − 1] is exactly the sum over l…r. For l = 1 the subtracted total is 0. Negative values change nothing in this argument.",
    complexity="O(n + q) time, O(n) memory. Direct: add up each range, up to n·q = 4 · 10^10 steps at the limits. For a day of 24 hours and ten questions the direct sum is just as good. Totals reach 2 · 10^14, so C++ and Rust need 64 bits.",
    failure="Subtracting total[l]. Hour l then disappears from its own range.",
    transfer_q="The owner wants the *average* of each range, rounded down. What do you have to be careful about when the balance is negative, in C++ compared with Python?",
    cpp=r"""
    #include <cstdint>
    #include <iostream>
    #include <vector>

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n, q;
        if (!(std::cin >> n >> q)) return 1;
        // Each value fits 32 bits, but the totals reach 2e14.
        std::vector<std::int64_t> total(static_cast<std::size_t>(n) + 1, 0);
        for (int i = 1; i <= n; ++i) {
            std::int64_t value;
            std::cin >> value;
            total[i] = total[i - 1] + value;
        }
        while (q-- > 0) {
            int l, r;
            std::cin >> l >> r;
            std::cout << total[r] - total[l - 1] << '\n';
        }
    }
    """,
    rust=r"""
    use std::fmt::Write;
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|w| w.parse::<i64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let q = numbers.next().expect("q") as usize;

        // i64, because 200,000 values of 10^9 add up to 2 * 10^14.
        let mut total = vec![0_i64; n + 1];
        for i in 1..=n {
            total[i] = total[i - 1] + numbers.next().expect("value");
        }

        let mut out = String::new();
        for _ in 0..q {
            let l = numbers.next().expect("l") as usize;
            let r = numbers.next().expect("r") as usize;
            writeln!(out, "{}", total[r] - total[l - 1]).expect("write to string");
        }
        print!("{out}");
    }
    """,
)


def gen_bookings(rng, i):
    n, m = rng.randint(1, 8), rng.randint(0, 6)
    rows = []
    for _ in range(m):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)} {rng.randint(1, 4)}\n")
    return f"{n} {m}\n" + "".join(rows)


def _many_bookings():
    import random
    rng = random.Random(12)
    n, m = 2000, 1200
    rows = []
    for _ in range(m):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)} {rng.randint(1, 10**9)}\n")
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B03-E06", slot="guided", title="The fullest day", family="range-add-peak", skill="difference-array", level=1070, minutes=17,
    statement="""
    A campsite is open for `n` days, numbered 1 to `n`. It has `m` bookings. A booking `l r k` means that `k` tents stand on the site on each of the days `l` to `r`, both included.

    Find the largest number of tents on a single day and the **first** day on which it is reached.
    """,
    input="First line: `n` and `m`. Then `m` lines with `l`, `r` and `k`.", output="Two integers: the largest number of tents and the first day with that number.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ m ≤ 200,000, 1 ≤ l ≤ r ≤ n, 1 ≤ k ≤ 10^9",
    samples=["6 3\n2 4 3\n1 2 5\n4 6 1\n"],
    tests=["1 0\n", "5 0\n", "3 1\n3 3 7\n", "4 2\n1 2 5\n3 4 5\n", "5 2\n1 3 2\n3 5 2\n", "3 3\n1 3 1000000000\n1 3 1000000000\n1 3 1000000000\n", _many_bookings()],
    gen=gen_bookings, n=12,
    solution=r"""
    n, m = map(int, input().split())
    change = [0] * (n + 2)
    for _ in range(m):
        l, r, k = map(int, input().split())
        change[l] += k
        change[r + 1] -= k
    tents = 0
    most = 0
    first = 1
    for day in range(1, n + 1):
        tents += change[day]
        if tents > most:
            most = tents
            first = day
    print(most, first)
    """,
    oracle=r"""
    n, m = map(int, input().split())
    tents = [0] * n
    for _ in range(m):
        l, r, k = map(int, input().split())
        for day in range(l - 1, r):
            tents[day] += k
    print(max(tents), tents.index(max(tents)) + 1)
    """,
    wrong=[("lets the tents leave one day too early", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 2)
    for _ in range(m):
        l, r, k = map(int, input().split())
        c[l] += k
        c[r] -= k
    t = most = 0
    first = 1
    for d in range(1, n + 1):
        t += c[d]
        if t > most:
            most, first = t, d
    print(most, first)
    """), ("reports the last of the fullest days", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 2)
    for _ in range(m):
        l, r, k = map(int, input().split())
        c[l] += k
        c[r + 1] -= k
    t = most = 0
    first = 1
    for d in range(1, n + 1):
        t += c[d]
        if t >= most:
            most, first = t, d
    print(most, first)
    """), ("has no place for bookings that end on the final day", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 1)
    for _ in range(m):
        l, r, k = map(int, input().split())
        c[l] += k
        c[r + 1] -= k
    t = most = 0
    first = 1
    for d in range(1, n + 1):
        t += c[d]
        if t > most:
            most, first = t, d
    print(most, first)
    """)],
    hints=[
        "On which days does the number of tents change because of one booking?",
        "Booking 2 4 3 on a site with 6 days: the tents per day are 0 3 3 3 0 0. The number changes on day 2 and on day 5 only.",
        "The number of tents on day d is the sum of all changes noted on days 1 to d.",
        "A list of changes with places 1 to n + 1. A booking that lasts until day n writes on day n + 1.",
        "For each booking add k at l and subtract k at r + 1. Then walk through the days with a running number and remember the best day.",
        "In the final walk: `tents += change[day]`, then compare with `most`. Which comparison keeps the first of several equal days?",
    ],
    proof="A booking contributes +k to the running number from day l on and −k from day r + 1 on, so k on exactly the days l…r and 0 elsewhere. Adding all bookings gives the number of tents on each day. The walk visits all days in order and replaces the best only for a strictly larger number, so it returns the first fullest day. With no bookings it returns 0 on day 1.",
    complexity="O(n + m) time, O(n) memory. Direct: write each booking on all its days, up to n·m = 4 · 10^10 steps. For a season of 200 days and 100 bookings that is only 20,000 steps, so the direct loop is fine there. The largest number is 2 · 10^14 and needs 64 bits.",
    failure="Subtracting at day r. The statement includes day r, so the tents leave the day after.",
    transfer_q="How would you find the number of days on which *at least* c tents stand on the site, for many different values of c?",
)


def gen_vouchers(rng, i):
    n = rng.randint(2, 9)
    lo, hi = (1, 6) if i % 2 else (-4, 4)
    return f"{n} {rng.randint(2 * lo, 2 * hi)}\n{' '.join(str(rng.randint(lo, hi)) for _ in range(n))}\n"


exercise(
    id="B03-E07", slot="guided", title="Two vouchers", family="pair-earliest-finish", skill="pair-lookup", level=1120, minutes=22,
    statement="""
    A machine prints vouchers one after another. Voucher `i` has value `v[i]`, and values can be negative for corrections. You want to hand in exactly two **different** vouchers that are worth exactly `t` together.

    You stop as early as possible. So among all suitable pairs of positions i < j, choose the one with the smallest `j`. If there are several choices for `i`, take the largest `i`, the voucher printed most recently. Print `i` and `j`, or `none` if there is no suitable pair.
    """,
    input="First line: `n` and `t`. Second line: `n` values in printing order. Positions are counted from 1.", output="Two positions `i` and `j`, or `none`.",
    constraints="2 ≤ n ≤ 200,000, −10^9 ≤ value ≤ 10^9, −2·10^9 ≤ t ≤ 2·10^9",
    samples=["5 10\n5 8 5 2 5\n", "3 10\n5 1 2\n"],
    tests=["2 0\n0 0\n", "2 6\n3 4\n", "6 7\n3 3 3 4 4 3\n", "4 0\n-5 1 5 -1\n", "3 2000000000\n1000000000 7 1000000000\n", "3 -2000000000\n-1000000000 -1000000000 0\n", "4 9\n8 2 7 1\n",
           "5000 199999\n" + " ".join(str(2 * (i * 7919 % 49999)) for i in range(4999)) + " " + str(199999 - 2 * (1234 * 7919 % 49999)) + "\n"],
    gen=gen_vouchers, n=13,
    solution=r"""
    n, t = map(int, input().split())
    values = list(map(int, input().split()))
    place = {}
    answer = "none"
    for j, value in enumerate(values, 1):
        needed = t - value
        if needed in place:
            answer = f"{place[needed]} {j}"
            break
        place[value] = j
    print(answer)
    """,
    oracle=r"""
    n, t = map(int, input().split())
    v = list(map(int, input().split()))

    def search():
        for j in range(1, n):
            want = t - v[j]
            for i in range(j - 1, -1, -1):
                if v[i] == want:
                    return f"{i + 1} {j + 1}"
        return "none"

    print(search())
    """,
    wrong=[("notes the voucher before asking, so one voucher pairs with itself", r"""
    n, t = map(int, input().split())
    place = {}
    answer = "none"
    for j, v in enumerate(map(int, input().split()), 1):
        place[v] = j
        if t - v in place:
            answer = f"{place[t - v]} {j}"
            break
    print(answer)
    """), ("sorts the values and prints positions in the sorted list", r"""
    n, t = map(int, input().split())
    a = sorted(map(int, input().split()))
    lo, hi = 0, n - 1
    while lo < hi and a[lo] + a[hi] != t:
        if a[lo] + a[hi] < t:
            lo += 1
        else:
            hi -= 1
    print(f"{lo + 1} {hi + 1}" if lo < hi else "none")
    """), ("keeps the first place of a repeated value instead of the latest", r"""
    n, t = map(int, input().split())
    place = {}
    answer = "none"
    for j, v in enumerate(map(int, input().split()), 1):
        if t - v in place:
            answer = f"{place[t - v]} {j}"
            break
        place.setdefault(v, j)
    print(answer)
    """), ("refuses pairs of equal values", r"""
    n, t = map(int, input().split())
    place = {}
    answer = "none"
    for j, v in enumerate(map(int, input().split()), 1):
        if t - v in place and t - v != v:
            answer = f"{place[t - v]} {j}"
            break
        place[v] = j
    print(answer)
    """)],
    hints=[
        "When voucher j comes out of the machine, which single value would complete it? Did you already see it?",
        "t = 10, values 5 8 5 2 5. At position 1 a 5 is needed, but nothing came before. At position 3 a 5 is needed, and there is one at position 1. Answer: 1 3.",
        "Before voucher j, know for each value seen so far its latest position. The voucher j itself must not be included yet.",
        "A map from value to latest position. Sorting would lose the printing order, and here the order decides which pair is wanted.",
        "For each position j: compute t − v[j]. If it is in the map, print the stored position and j, and stop. Otherwise store v[j] with position j.",
        "Inside the loop the question `if needed in place` comes first. `place[value] = j` comes last and overwrites older positions on purpose.",
    ],
    proof="Before step j the map contains exactly the values at positions 1…j − 1, each with its latest position. So at step j we find a partner exactly when a suitable i < j exists, and we get the largest such i. We stop at the first j with a partner, so j is minimal. Position j is not in the map when we ask, so a voucher is never paired with itself, while two equal values at different positions are.",
    complexity="O(n) on average and O(n) memory. Direct: compare each voucher with all earlier ones, n²/2 steps. For 2,000 vouchers that is 2 million and fine, for 200,000 it is 2 · 10^10. Sorting with carried positions costs O(n log n), but it finds *some* pair, not the earliest one.",
    failure="Storing the voucher before asking. With t = 10 the first 5 then becomes its own partner.",
    transfer_q="You want the pair with the smallest `i` instead of the smallest `j`. Which position do you have to keep for repeated values, and can you still stop at the first hit?",
    cpp=r"""
    #include <cstdint>
    #include <iostream>
    #include <unordered_map>

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n;
        std::int64_t t;
        if (!(std::cin >> n >> t)) return 1;
        std::unordered_map<std::int64_t, int> place;
        place.reserve(static_cast<std::size_t>(n));
        for (int j = 1; j <= n; ++j) {
            std::int64_t value;
            std::cin >> value;
            // t - value can reach 3e9, so 32 bits would overflow here.
            auto partner = place.find(t - value);
            if (partner != place.end()) {
                std::cout << partner->second << ' ' << j << '\n';
                return 0;
            }
            place[value] = j;  // only after asking; keeps the latest position
        }
        std::cout << "none\n";
    }
    """,
    rust=r"""
    use std::collections::HashMap;
    use std::io::{self, Read};

    fn earliest_pair(values: &[i64], target: i64) -> Option<(usize, usize)> {
        let mut place: HashMap<i64, usize> = HashMap::with_capacity(values.len());
        for (index, &value) in values.iter().enumerate() {
            let j = index + 1;
            if let Some(&i) = place.get(&(target - value)) {
                return Some((i, j));
            }
            place.insert(value, j); // only after asking; keeps the latest position
        }
        None
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let numbers: Vec<i64> = text
            .split_ascii_whitespace()
            .map(|w| w.parse().expect("integer"))
            .collect();
        match earliest_pair(&numbers[2..], numbers[1]) {
            Some((i, j)) => println!("{i} {j}"),
            None => println!("none"),
        }
    }
    """,
)


def gen_note(rng, i):
    rows = []
    for _ in range(rng.randint(1, 14)):
        r = rng.random()
        rows.append("undo" if r < .33 else "redo" if r < .55 else "add " + rng.choice(("sun", "tea", "map", "owl", "ice")))
    return f"{len(rows)}\n" + "\n".join(rows) + "\n"


exercise(
    id="B03-E08", slot="guided", title="The note with an undo button", family="undo-redo-text", skill="stack-queue", level=1060, minutes=18,
    statement="""
    A tiny note app understands three commands:

    - `add w` puts the word `w` at the end of the note,
    - `undo` takes back the most recent `add` that is still in effect,
    - `redo` repeats the most recent `add` that was taken back.

    If there is nothing to undo or redo, the command does nothing. After a new `add`, everything that was taken back earlier is lost and cannot be redone. Print the note after all commands.
    """,
    input="First line: `n`. Then `n` lines, one command each. Words consist of lowercase letters.", output="The words of the note separated by spaces, or `empty` if there are none.",
    constraints="1 ≤ n ≤ 200,000, words have 1 to 10 letters",
    samples=["6\nadd tea\nadd with\nadd milk\nundo\nundo\nredo\n", "2\nadd owl\nundo\n"],
    tests=["1\nundo\n", "1\nredo\n", "5\nadd a\nundo\nadd b\nredo\nredo\n", "7\nadd a\nadd b\nadd c\nundo\nundo\nundo\nredo\n", "6\nadd a\nadd b\nundo\nundo\nredo\nredo\n", "4\nadd undo\nadd redo\nundo\nundo\n"],
    gen=gen_note, n=13,
    solution=r"""
    note = []
    taken_back = []
    for _ in range(int(input())):
        command = input().split()
        if command[0] == "add":
            note.append(command[1])
            taken_back.clear()
        elif command[0] == "undo":
            if note:
                taken_back.append(note.pop())
        else:
            if taken_back:
                note.append(taken_back.pop())
    print(*note if note else ["empty"])
    """,
    oracle=r"""
    # one timeline of words and a marker: everything left of it is visible
    timeline, marker = [], 0
    for _ in range(int(input())):
        line = input()
        if line == "undo":
            marker = max(0, marker - 1)
        elif line == "redo":
            marker = min(len(timeline), marker + 1)
        else:
            timeline = timeline[:marker] + [line[4:]]
            marker += 1
    print(" ".join(timeline[:marker]) or "empty")
    """,
    wrong=[("keeps old undone words after a new add", r"""
    note, back = [], []
    for _ in range(int(input())):
        c = input().split()
        if c[0] == "add":
            note.append(c[1])
        elif c[0] == "undo":
            if note:
                back.append(note.pop())
        elif back:
            note.append(back.pop())
    print(*note if note else ["empty"])
    """), ("redoes the word that was taken back first", r"""
    note, back = [], []
    for _ in range(int(input())):
        c = input().split()
        if c[0] == "add":
            note.append(c[1])
            back.clear()
        elif c[0] == "undo":
            if note:
                back.append(note.pop())
        elif back:
            note.append(back.pop(0))
    print(*note if note else ["empty"])
    """)],
    hints=[
        "Which word does `undo` need: the oldest or the newest? And which one does `redo` need?",
        "add a, add b, undo, undo. Two words are taken back, b first and then a. A `redo` must bring back a, the one that was taken back last.",
        "The note holds the words in effect, in order. A second pile holds the words that can be redone, with the next one on top.",
        "Two stacks. `undo` moves one word from the first to the second, `redo` moves one back.",
        "On `add`: put the word on the note and clear the second pile. On `undo` and `redo`: move the top word to the other pile, if there is one.",
        "`taken_back.append(note.pop())` is the whole undo, once you have checked that `note` is not empty.",
    ],
    proof="The first stack always contains the adds in effect in order, so its top is the most recent one, as `undo` requires. Undone words go on the second stack, so its top is the word taken back last, as `redo` requires. An `add` clears the second stack, exactly as the rule says. Empty stacks leave the state unchanged.",
    complexity="O(n) in total: each command moves at most one word, and a word is cleared at most once. Direct: copy the whole note after every command to be able to go back. For 500 commands this is fine, for 200,000 it can copy about 10^10 words.",
    failure="Forgetting to clear the redo pile. After add a, undo, add b, a redo would bring back a behind b, a note that never existed.",
    transfer_q="The app now remembers only the last 100 adds for undo. At which end must old entries be removed, and which structure does that well?",
)


def gen_bus(rng, i):
    n, m = rng.randint(2, 7), rng.randint(1, 6)
    rows = []
    for _ in range(m):
        s = rng.randint(1, n - 1)
        rows.append(f"{s} {rng.randint(s + 1, n)} {rng.randint(1, 4)}\n")
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B03-E09", slot="debug", title="The seat that stays warm", family="seats-between-stops", skill="difference-array", level=1050, minutes=15,
    statement="""
    A bus line has `n` stops. A group `s t k` boards at stop `s` and gets off at stop `t`: `k` people, who need seats on the way from `s` to `t`. At every stop people get off **before** others board, so a seat freed at a stop can be used again right there.

    The program should print the smallest number of seats the bus needs. For two groups, 1 → 3 and 3 → 5 with four people each, it demands 8 seats. Four are enough. Repair it.
    """,
    input="First line: `n` and `m`. Then `m` lines with `s`, `t` and `k`.", output="The smallest sufficient number of seats.",
    constraints="2 ≤ n ≤ 200,000, 1 ≤ m ≤ 200,000, 1 ≤ s < t ≤ n, 1 ≤ k ≤ 1000",
    samples=["5 2\n1 3 4\n3 5 4\n"],
    tests=["2 1\n1 2 9\n", "4 3\n1 2 1\n2 3 1\n3 4 1\n", "4 2\n1 4 2\n2 3 5\n", "5 3\n1 5 1\n1 2 3\n4 5 6\n", "3 2\n1 3 1000\n1 3 1000\n", "6 4\n1 3 2\n2 4 2\n3 5 2\n4 6 2\n"],
    gen=gen_bus, n=13,
    starter=r"""
    n, m = map(int, input().split())
    change = [0] * (n + 2)
    for _ in range(m):
        s, t, k = map(int, input().split())
        change[s] += k
        change[t + 1] -= k
    people = 0
    seats = 0
    for stop in range(1, n + 1):
        people += change[stop]
        seats = max(seats, people)
    print(seats)
    """,
    solution=r"""
    n, m = map(int, input().split())
    change = [0] * (n + 1)
    for _ in range(m):
        s, t, k = map(int, input().split())
        change[s] += k
        change[t] -= k
    people = 0
    seats = 0
    for stop in range(1, n + 1):
        people += change[stop]
        seats = max(seats, people)
    print(seats)
    """,
    oracle=r"""
    n, m = map(int, input().split())
    groups = [tuple(map(int, input().split())) for _ in range(m)]
    # look at each ride from stop i to stop i + 1
    print(max(sum(k for s, t, k in groups if s <= i and i + 1 <= t) for i in range(1, n)))
    """,
    wrong=[("frees only one seat per group", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 1)
    for _ in range(m):
        s, t, k = map(int, input().split())
        c[s] += k
        c[t] -= 1
    p = best = 0
    for i in range(1, n + 1):
        p += c[i]
        best = max(best, p)
    print(best)
    """), ("assumes that boarding also happens one stop later", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 2)
    for _ in range(m):
        s, t, k = map(int, input().split())
        c[s + 1] += k
        c[t] -= k
    p = best = 0
    for i in range(1, n + 1):
        p += c[i]
        best = max(best, p)
    print(best)
    """)],
    hints=[
        "At which stop does a person who gets off at stop t stop needing the seat?",
        "One group 1 → 2 and one group 2 → 3, one person each. Write down the people on the way 1–2 and on the way 2–3. The bus never carries two.",
        "Let the running number after stop i be the people on the way from stop i to stop i + 1.",
        "The list of changes is the right structure. Only one of its two borders is wrong.",
        "Compare the statement “both included” in the campsite task with this one. Here the stop t does not belong to the time in which a seat is needed.",
        "Look at `change[t + 1] -= k`. Which stop should the seats become free at? Afterwards no place n + 1 is needed.",
    ],
    proof="A group sits exactly on the rides from stop i to i + 1 with s ≤ i < t. With +k at s and −k at t, the running number after stop i contains k for exactly these i. So it equals the number of people on that ride. The bus needs a seat for each person on the fullest ride, and that many are enough, because freed seats are used again.",
    complexity="O(n + m) time, O(n) memory. Direct: check all groups for each ride, n·m steps. For a bus with 30 stops and 50 groups that is 1,500 steps and fine, for the limits here it is 4 · 10^10.",
    failure="Copying a template with `r + 1` without asking whether the last position belongs to the range. Here it does not.",
    transfer_q="Suppose people board before the others get off. Which line changes, and what happens at the last stop?",
)


def gen_brackets(rng, i):
    pairs = ("()", "[]", "{}")
    s = ""
    for _ in range(rng.randint(1, 5)):
        p = rng.choice(pairs)
        s = rng.choice((p + s, s + p, p[0] + s + p[1]))
    if i % 3:
        k = rng.randrange(len(s))
        s = s[:k] + rng.choice("()[]{}") + s[k + rng.randint(0, 1):]
    return s + "\n"


exercise(
    id="B03-E10", slot="debug", title="The first bad bracket", family="bracket-first-error", skill="stack-queue", level=1080, minutes=17,
    statement="""
    An editor checks text that consists only of the brackets `()[]{}`. It should name the first position at which the text is certainly broken:

    - `0` if everything is correctly nested and closed,
    - the position of the first bracket that cannot be right, whatever follows,
    - the length plus 1 if the text ends while brackets are still open.

    The program accepts `(]`, although a square bracket cannot close a round one. Find the reason and repair it.
    """,
    input="One line of brackets.", output="One integer as described. Positions are counted from 1.", constraints="1 to 100,000 brackets",
    samples=["([]{})\n", "([)]\n"],
    tests=["(]\n", ")\n", "((\n", "()]\n", "{[()]}[\n", "[](){}\n", "([{}])}\n", "(((((((((())))))))))\n"],
    gen=gen_brackets, n=13,
    starter=r"""
    text = input().strip()
    waiting = []
    answer = 0
    for position, bracket in enumerate(text, 1):
        if bracket in "([{":
            waiting.append(bracket)
        elif waiting:
            waiting.pop()
        else:
            answer = position
            break
    if answer == 0 and waiting:
        answer = len(text) + 1
    print(answer)
    """,
    solution=r"""
    text = input().strip()
    opener = {")": "(", "]": "[", "}": "{"}
    waiting = []
    answer = 0
    for position, bracket in enumerate(text, 1):
        if bracket in "([{":
            waiting.append(bracket)
        elif waiting and waiting[-1] == opener[bracket]:
            waiting.pop()
        else:
            answer = position
            break
    if answer == 0 and waiting:
        answer = len(text) + 1
    print(answer)
    """,
    oracle=r"""
    text = input().strip()

    def leftover(s):
        # remove finished pairs until nothing changes
        while True:
            t = s.replace("()", "").replace("[]", "").replace("{}", "")
            if t == s:
                return s
            s = t

    answer = 0
    for end in range(1, len(text) + 1):
        if any(c in ")]}" for c in leftover(text[:end])):
            answer = end
            break
    if answer == 0 and leftover(text):
        answer = len(text) + 1
    print(answer)
    """,
    wrong=[("counts each kind on its own", r"""
    text = input().strip()
    opener = {")": "(", "]": "[", "}": "{"}
    n = {"(": 0, "[": 0, "{": 0}
    answer = 0
    for p, b in enumerate(text, 1):
        if b in n:
            n[b] += 1
        else:
            n[opener[b]] -= 1
            if n[opener[b]] < 0:
                answer = p
                break
    if answer == 0 and any(n.values()):
        answer = len(text) + 1
    print(answer)
    """), ("reports text that ends too early as correct", r"""
    text = input().strip()
    opener = {")": "(", "]": "[", "}": "{"}
    waiting = []
    answer = 0
    for p, b in enumerate(text, 1):
        if b in "([{":
            waiting.append(b)
        elif waiting and waiting[-1] == opener[b]:
            waiting.pop()
        else:
            answer = p
            break
    print(answer)
    """)],
    hints=[
        "What does the program check when a closing bracket arrives? And what should it check?",
        "In `([)]` the third character is `)`. The bracket that is waiting on top is `[`. So position 3 is already broken.",
        "A closing bracket must match the opening bracket that is still open and was opened *last*.",
        "The stack is right: its top is the last open bracket. The program removes the top without looking at it.",
        "On a closing bracket, continue only if something is waiting *and* its kind fits. In every other case this position is the answer.",
        "Prepare a map from closing to opening bracket, for example `opener[\")\"] == \"(\"`. Compare it with `waiting[-1]` in the `elif`.",
    ],
    proof="The stack holds the open brackets in order. If a closing bracket fits the top, that pair is finished and the rest stays open. If it does not fit or nothing is open, no continuation can help, because the bracket opened last must be closed first. Before that point every beginning can still be completed by closing the open brackets, so this position is the first certain error. At the end, open brackets mean that something is missing.",
    complexity="O(n) time, O(n) memory for the stack. Direct: check each beginning of the text from scratch, n²/2 steps or more. For a line of 80 characters that is fine, for 100,000 it is at least 5 · 10^9.",
    failure="Counting brackets per kind. `([)]` has equal counts at the end and never goes negative, but the nesting is broken.",
    transfer_q="Only round brackets are allowed now. Can you replace the stack by something smaller?",
)


def gen_coins(rng, i):
    a = rng.randint(2, 7)
    b = rng.randint(a + 1, 12)
    return f"{a} {b} {rng.randint(1, 60)}\n"


exercise(
    id="B03-E11", slot="contrast", title="Break the cash machine", family="coins-one-a-b", skill="greedy-choice", level=1100, minutes=20,
    statement="""
    A country has coins of 1, `a` and `b`, with 1 < a < b. A machine must pay the amount `s` with as few coins as possible. There are enough coins of each kind.

    The flawed program always takes the largest coin that still fits. That is right for some countries. Supply legal values for which it uses too many coins, then write a correct version.
    """,
    input="Three integers `a`, `b` and `s`.", output="The smallest number of coins.", constraints="1 < a < b ≤ 1000, 1 ≤ s ≤ 100,000",
    samples=["5 10 27\n"], tests=["3 4 6\n", "2 3 1\n", "5 8 18\n", "9 10 18\n", "2 4 7\n", "7 1000 99999\n", "999 1000 99900\n", "15 25 30\n", "4 5 12\n"],
    gen=gen_coins, n=13,
    flawed=r"""
    a, b, s = map(int, input().split())
    coins = s // b
    s %= b
    coins += s // a
    s %= a
    coins += s
    print(coins)
    """,
    valid=r"""
    parts = input().split()
    ok = len(parts) == 3
    if ok:
        a, b, s = map(int, parts)
        ok = 1 < a < b <= 1000 and 1 <= s <= 100000
    print("valid" if ok else "invalid: need 1 < a < b <= 1000 and 1 <= s <= 100000")
    """,
    solution=r"""
    a, b, s = map(int, input().split())
    best = s
    for large in range(s // b + 1):
        rest = s - large * b
        coins = large + rest // a + rest % a
        if coins < best:
            best = coins
    print(best)
    """,
    oracle=r"""
    a, b, s = map(int, input().split())
    fewest = [0] * (s + 1)
    for amount in range(1, s + 1):
        best = fewest[amount - 1]
        if amount >= a and fewest[amount - a] < best:
            best = fewest[amount - a]
        if amount >= b and fewest[amount - b] < best:
            best = fewest[amount - b]
        fewest[amount] = best + 1
    print(fewest[s])
    """,
    wrong=[("takes the better of two orders: as many b as possible, or no b at all", r"""
    a, b, s = map(int, input().split())
    first = s // b + s % b // a + s % b % a
    second = s // a + s % a
    print(min(first, second))
    """), ("tries only one large coin fewer", r"""
    a, b, s = map(int, input().split())
    top = s // b
    best = s
    for large in (top, max(0, top - 1)):
        r = s - large * b
        best = min(best, large + r // a + r % a)
    print(best)
    """)],
    hints=[
        "Taking the largest coin leaves a rest. When is that rest expensive to pay?",
        "Coins 1, 3, 4 and the amount 6. The largest coin first gives 4 + 1 + 1, three coins. Can you do it with two?",
        "Once the number of b-coins is fixed, the rest is paid with a and 1. For these two, taking as many a as possible is always best.",
        "No table is needed. The number of b-coins can only be 0 to s // b, so a single loop covers all cases.",
        "For each possible number of b-coins, compute the rest, pay it with a-coins and then ones, and keep the smallest total.",
        "For a rest r the number of small coins is `r // a + r % a`. How many turns does the loop make for s = 100,000 and b = 3?",
    ],
    proof="Fix the number of b-coins. In the rest, a ones can always be exchanged for a single a-coin, which saves a − 1 coins. So a best payment uses fewer than a ones, and that is r // a coins of value a and r % a ones. The loop tries every possible number of b-coins, so it finds the overall minimum. The flawed program tries only the largest number of b-coins.",
    complexity="O(s / b) turns, at most 33,334. Direct: try all numbers of a-coins and b-coins, up to (s/a)·(s/b) combinations, fine for s = 1000 and slow for 100,000. The largest-first rule is O(1) and right when each coin divides the next, for example 1, 5, 10.",
    failure="Trusting a rule because it works for the coins in your pocket. Real currencies are designed so that it works.",
    transfer_q="If a divides b, the largest-first rule is always right. How do you adapt the exchange argument to show it?",
)


def gen_count_pairs(rng, i):
    n = rng.randint(1, 9)
    return f"{n} {rng.randint(0, 10)}\n{' '.join(str(rng.randint(0, 5)) for _ in range(n))}\n"


exercise(
    id="B03-E12", slot="contrast", title="Break the pair counter", family="pair-count-duplicates", skill="pair-lookup", level=1110, minutes=18,
    statement="""
    A shop offers a discount when two different items cost exactly `t` together. The manager wants to know how many pairs of items qualify. Items with the same price are still different items. A pair is counted once, whichever item is named first.

    The flawed program puts the prices into a set and looks for partners. Supply a legal list for which its count is wrong, then write a correct version.
    """,
    input="First line: `n` and `t`. Second line: `n` prices.", output="The number of pairs of positions i < j whose prices add up to `t`.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ price ≤ 10^9, 0 ≤ t ≤ 2·10^9",
    samples=["4 10\n3 7 4 6\n"], tests=["1 10\n5\n", "2 10\n5 5\n", "3 10\n3 3 7\n", "4 10\n5 5 5 5\n", "5 0\n0 0 0 1 0\n", "3 2000000000\n1000000000 1000000000 1\n", "3 1\n9 9 9\n", "1500 2\n" + " ".join(["1"] * 1500) + "\n"],
    gen=gen_count_pairs, n=12,
    flawed=r"""
    n, t = map(int, input().split())
    prices = set(map(int, input().split()))
    found = 0
    for price in prices:
        if t - price in prices:
            found += 1
    print(found // 2)
    """,
    valid=r"""
    n, t = map(int, input().split())
    p = list(map(int, input().split()))
    ok = 1 <= n <= 200000 and len(p) == n and 0 <= t <= 2 * 10**9 and all(0 <= x <= 10**9 for x in p)
    print("valid" if ok else "invalid: need n prices from 0 to 10^9 and t from 0 to 2*10^9")
    """,
    solution=r"""
    n, t = map(int, input().split())
    earlier = {}
    pairs = 0
    for price in map(int, input().split()):
        pairs += earlier.get(t - price, 0)
        earlier[price] = earlier.get(price, 0) + 1
    print(pairs)
    """,
    oracle=r"""
    n, t = map(int, input().split())
    p = list(map(int, input().split()))
    print(sum(p[i] + p[j] == t for i in range(n) for j in range(i + 1, n)))
    """,
    wrong=[("counts each item as a partner of itself", r"""
    n, t = map(int, input().split())
    p = list(map(int, input().split()))
    c = {}
    for x in p:
        c[x] = c.get(x, 0) + 1
    print(sum(c.get(t - x, 0) for x in p) // 2)
    """), ("notes the price before asking", r"""
    n, t = map(int, input().split())
    c = {}
    pairs = 0
    for x in map(int, input().split()):
        c[x] = c.get(x, 0) + 1
        pairs += c.get(t - x, 0)
    print(pairs)
    """), ("remembers that a price occurred, but not how often", r"""
    n, t = map(int, input().split())
    seen = set()
    pairs = 0
    for x in map(int, input().split()):
        if t - x in seen:
            pairs += 1
        seen.add(x)
    print(pairs)
    """)],
    hints=[
        "What does a set do with two items of the same price? What should happen to them here?",
        "Prices 3, 3, 7 and t = 10. The pairs are (1st, 3rd) and (2nd, 3rd). The flawed program finds only one.",
        "When you reach an item, it forms one new pair with *every* earlier item of the needed price.",
        "A map from price to the number of earlier items with that price. A set forgets the number.",
        "For each item in order: add the number of earlier items that cost t − price. Then count this item as an earlier one.",
        "`pairs += earlier.get(t - price, 0)` comes before the count of `price` goes up. For the prices 5, 5, 5, 5 and t = 10 the additions are 0, 1, 2, 3.",
    ],
    proof="Each qualifying pair i < j is counted exactly once, at the moment item j is processed, because then item i is among the earlier items and item j is not. At that moment we add the number of earlier items with price t − p[j], which is the number of valid partners i. So the sum is the number of qualifying pairs, with equal prices handled correctly.",
    complexity="O(n) on average and O(n) memory. Direct: test all pairs, n²/2 steps. That is fine up to a few thousand items and the best way to check this program. For 200,000 equal items the answer is about 2 · 10^10, which needs 64 bits in C++ and Rust.",
    failure="Halving a count from a set. It loses every duplicate and mishandles prices that are exactly half of t.",
    transfer_q="Now a pair counts only if its two items are at least d positions apart. When should an item be added to the map?",
)

"""Band B02 (800-999), practice exercises E01-E12."""
from authoring import exercise


def gen_corridor(rng, i):
    n = rng.randint(1, 6)
    s = rng.randint(1, n)
    return f"{n} {s}\n{''.join(rng.choice('LR') for _ in range(rng.randint(1, 14)))}\n"


exercise(
    id="B02-E01", slot="guided", title="The robot between two walls", family="corridor-bumps", skill="simulation", level=800, minutes=12,
    statement="""
    A cleaning robot stands in a corridor of `n` cells, numbered 1 to `n` from left to right. It starts on cell `s` and receives one command after another. `L` means one cell to the left, `R` means one cell to the right.

    If a command would take the robot out of the corridor, it hits the wall. It stays on its cell, and the hit is counted. Find the final cell and the number of hits.
    """,
    input="First line: `n` and `s`. Second line: the commands, a string of `L` and `R`.",
    output="Two integers: the final cell and the number of hits.",
    constraints="1 ≤ s ≤ n ≤ 1000, 1 to 5000 commands",
    samples=["4 2\nLLRRRR\n"],
    tests=["1 1\nLRLR\n", "5 1\nL\n", "5 5\nR\n", "5 1\nRRRR\n", "3 3\nLLLRRR\n", "1000 500\n" + "R" * 700 + "L" * 1300 + "\n"],
    gen=gen_corridor, n=12,
    solution=r"""
    n, cell = map(int, input().split())
    hits = 0
    for command in input().strip():
        target = cell + 1 if command == "R" else cell - 1
        if 1 <= target <= n:
            cell = target
        else:
            hits += 1
    print(cell, hits)
    """,
    oracle=r"""
    from itertools import groupby
    n, cell = map(int, input().split())
    hits = 0
    for side, group in groupby(input().strip()):
        length = len(list(group))
        free = n - cell if side == "R" else cell - 1
        moved = min(free, length)
        cell += moved if side == "R" else -moved
        hits += length - moved
    print(cell, hits)
    """,
    wrong=[("counts arriving at the last cell as a hit", r"""
    n, cell = map(int, input().split())
    hits = 0
    for command in input().strip():
        cell += 1 if command == "R" else -1
        cell = max(1, min(n, cell))
        if cell == 1 or cell == n:
            hits += 1
    print(cell, hits)
    """), ("adds up all moves and applies the walls only at the end", r"""
    n, s = map(int, input().split())
    text = input().strip()
    cell = s + text.count("R") - text.count("L")
    hits = 0
    if cell < 1:
        hits = 1 - cell
        cell = 1
    elif cell > n:
        hits = cell - n
        cell = n
    print(cell, hits)
    """)],
    hints=[
        "Two numbers describe everything: where the robot is and how often it has hit a wall. What does one command do to them?",
        "Take 4 cells, start on cell 2, commands `LL`. The first command reaches cell 1. The second one hits the wall. So the result is cell 1 and 1 hit.",
        "After every command the robot is on a cell from 1 to n. A command either changes the cell or the counter, never both.",
        "Two integers are enough. There is no need to store the corridor or the visited cells.",
        "For each command: compute the target cell. If it lies inside the corridor, move there. Otherwise add one hit.",
        "Inside the loop: `target = cell + 1 if command == \"R\" else cell - 1`, then test `1 <= target <= n`.",
    ],
    proof="The starting cell is given. Assume the cell and the counter are right before a command. The target tells exactly whether the move is possible. If it is, only the cell changes, otherwise only the counter. So both are right after the command, and by repetition at the end.",
    complexity="O(m) time for m commands and O(1) extra space. With at most 5000 commands the direct loop is all you need.",
    failure="Moving first and correcting afterwards. Then arriving at cell n looks the same as bumping into the wall behind it.",
    transfer_q="The corridor becomes a ring: right of cell n is cell 1. Which part of the program disappears, and can you now add up all moves at once?",
)


def gen_album(rng, i):
    k = rng.randint(1, 5)
    n = rng.randint(0, 14)
    return f"{k} {n}\n{' '.join(str(rng.randint(1, k)) for _ in range(n))}\n"


exercise(
    id="B02-E02", slot="guided", title="One more full album", family="album-next-set", skill="counting", level=840, minutes=14,
    statement="""
    A sticker album has `k` different pictures, numbered 1 to `k`. Mira owns `n` loose stickers, many of them doubles. A full album needs one sticker of every picture, and each sticker can be used once.

    Mira fills as many albums as possible. After that, how many stickers must be bought, at least, to fill **one more** album?
    """,
    input="First line: `k` and `n`. Second line: `n` picture numbers. The line is empty if `n` is 0.",
    output="Two integers: the number of full albums and the number of stickers to buy for one more.",
    constraints="1 ≤ k ≤ 100,000, 0 ≤ n ≤ 100,000",
    samples=["3 7\n1 2 1 3 1 2 1\n"],
    tests=["1 0\n\n", "4 0\n\n", "1 5\n1 1 1 1 1\n", "3 2\n3 3\n", "2 4\n1 2 1 2\n", "4 5\n1 2 3 4 4\n"],
    gen=gen_album, n=12,
    solution=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    k, stickers = data[0], data[2:]
    count = [0] * (k + 1)
    for picture in stickers:
        count[picture] += 1
    full = min(count[1:])
    missing = 0
    for picture in range(1, k + 1):
        if count[picture] == full:
            missing += 1
    print(full, missing)
    """,
    oracle=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    k, pile = data[0], data[2:]
    full = 0
    while all(p in pile for p in range(1, k + 1)):
        for p in range(1, k + 1):
            pile.remove(p)
        full += 1
    print(full, sum(p not in pile for p in range(1, k + 1)))
    """,
    wrong=[("looks only at pictures Mira owns", r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    k, stickers = data[0], data[2:]
    count = {}
    for p in stickers:
        count[p] = count.get(p, 0) + 1
    full = min(count.values(), default=0)
    print(full, sum(1 for c in count.values() if c == full))
    """), ("counts pictures that were never there, forgetting that albums use stickers up", r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    k, stickers = data[0], data[2:]
    count = [0] * (k + 1)
    for p in stickers:
        count[p] += 1
    print(min(count[1:]), count[1:].count(0))
    """)],
    hints=[
        "There are two questions. How many complete sets are there? And which pictures are missing once those sets are gone?",
        "Pictures 1 to 3 with counts 4, 2, 1. One album is possible. Afterwards 3, 1, 0 are left, so only picture 3 is missing.",
        "The rarest picture limits the number of albums. A picture with zero copies counts as well.",
        "Picture numbers are small and dense, so a list with k + 1 counters fits. The picture number is the position.",
        "Count every sticker. The number of albums is the smallest counter. Then count how many pictures have exactly that smallest count.",
        "After counting: `full = min(count[1:])`. A picture is missing afterwards when `count[picture] - full` is zero.",
    ],
    proof="Every album uses one copy of each picture, so there are at most min(count) albums, and that many are possible. Then picture p has count[p] − min copies left. One more album needs exactly the pictures with zero left, which are those whose count equals the minimum, one sticker each.",
    complexity="O(n + k) time and O(k) space. Searching the pile again for every picture would take n·k steps, up to 10^10 at the limits.",
    failure="Counting only the pictures that appear in the input. A picture with no copies at all is exactly the one that blocks the album.",
    transfer_q="Now each album page needs two copies of picture 1 and one copy of every other. How do you change the counter of picture 1 before taking the minimum?",
)


def gen_stations(rng, i):
    n = rng.randint(1, 7)
    return f"{n}\n" + "".join(f"{rng.randint(1, 3)} {rng.randint(0, 3)}\n" for _ in range(n))


exercise(
    id="B02-E03", slot="guided", title="Where to charge", family="two-rule-choice", skill="argmin-ties", level=820, minutes=12,
    statement="""
    An electric van can reach `n` charging stations. For each one you know the price per unit and the detour in kilometres.

    The driver wants the lowest price. If several stations share it, the shortest detour decides. If that is equal too, the station listed first is taken. Print the number of the chosen station.
    """,
    input="First line: `n`. Then `n` lines with two integers: price and detour. Stations are numbered from 1 in this order.",
    output="The number of the chosen station.",
    constraints="1 ≤ n ≤ 100,000, 1 ≤ price ≤ 10^6, 0 ≤ detour ≤ 10^6",
    samples=["4\n30 5\n25 9\n25 4\n40 0\n"],
    tests=["1\n7 7\n", "3\n5 5\n5 5\n5 5\n", "3\n9 0\n3 8\n3 8\n", "2\n1 1000000\n1000000 0\n", "3\n2 3\n2 1\n1 9\n"],
    gen=gen_stations, n=12,
    solution=r"""
    n = int(input())
    best = None
    choice = 0
    for number in range(1, n + 1):
        price, detour = map(int, input().split())
        if best is None or (price, detour) < best:
            best = (price, detour)
            choice = number
    print(choice)
    """,
    oracle=r"""
    n = int(input())
    rows = [tuple(map(int, input().split())) for _ in range(n)]
    low = min(p for p, d in rows)
    near = min(d for p, d in rows if p == low)
    print([i for i, r in enumerate(rows, 1) if r[0] == low and r[1] == near][0])
    """,
    wrong=[("lets a later equal station take over", r"""
    n = int(input())
    best = (10**9, 10**9)
    choice = 0
    for number in range(1, n + 1):
        row = tuple(map(int, input().split()))
        if row <= best:
            best = row
            choice = number
    print(choice)
    """), ("demands that both numbers are no worse", r"""
    n = int(input())
    bp, bd = map(int, input().split())
    choice = 1
    for number in range(2, n + 1):
        p, d = map(int, input().split())
        if p <= bp and d < bd:
            bp, bd, choice = p, d, number
    print(choice)
    """)],
    hints=[
        "You need the number of a station, not its price. What do you have to remember while reading?",
        "Stations (25, 9) and (25, 4): same price, so the detour decides and the second wins. Stations (25, 9) and (30, 0): the price already decided.",
        "After reading some stations, the remembered one is the first station that is best among them.",
        "One remembered pair and one station number. No sorting is needed.",
        "Read the stations in order. If the new pair (price, detour) is strictly smaller than the remembered pair, remember it and its number.",
        "The test is `(price, detour) < best`. Python compares the second part only when the first parts are equal.",
    ],
    proof="The pair comparison is exactly the driver's rule: price first, detour only for equal prices. We replace the remembered station only for a strictly better pair, so among equal stations the first one stays. After the last station the remembered one is best among all.",
    complexity="O(n) time and O(1) space. Sorting all stations would also work in O(n log n), but you only need the first place.",
    failure="Requiring the new station to be at least as good in both numbers. A lower price must win even when the detour is much longer.",
    transfer_q="The driver now accepts the cheapest *total*: price · 40 plus detour · 3. Does your loop change, or only the thing it compares?",
)


def gen_jobs(rng, i):
    n = rng.randint(1, 8)
    return f"{n}\n" + "".join(f"{rng.randint(1, 3)} {rng.randint(1, 4)}\n" for _ in range(n))


exercise(
    id="B02-E04", slot="guided", title="The shared printer", family="print-queue-order", skill="sort-keys", level=880, minutes=15,
    statement="""
    A school printer collects `n` jobs before it starts. Each job has an urgency and a number of pages. The printer orders them like this:

    - higher urgency first,
    - for equal urgency, fewer pages first,
    - for equal urgency and pages, the job that arrived first.

    Print the job numbers in the order in which they are printed.
    """,
    input="First line: `n`. Then `n` lines with two integers: urgency and pages. Jobs are numbered from 1 in order of arrival.",
    output="The job numbers in printing order, on one line, separated by spaces.",
    constraints="1 ≤ n ≤ 100,000, 1 ≤ urgency ≤ 10, 1 ≤ pages ≤ 10^6",
    samples=["5\n2 10\n5 30\n2 4\n5 30\n5 7\n"],
    tests=["1\n1 1\n", "3\n1 9\n1 10\n1 100\n", "4\n3 3\n3 3\n3 3\n3 3\n", "3\n10 5\n9 1\n2 1\n", "4\n1 1\n2 2\n3 3\n4 4\n"],
    gen=gen_jobs, n=12,
    solution=r"""
    n = int(input())
    jobs = []
    for number in range(1, n + 1):
        urgency, pages = map(int, input().split())
        jobs.append((-urgency, pages, number))
    jobs.sort()
    print(*[number for _, _, number in jobs])
    """,
    oracle=r"""
    n = int(input())
    jobs = [tuple(map(int, input().split())) for _ in range(n)]
    order = [0] * n
    for i, (u, p) in enumerate(jobs):
        before = 0
        for j, (v, q) in enumerate(jobs):
            if v > u or (v == u and q < p) or (v == u and q == p and j < i):
                before += 1
        order[before] = i + 1
    print(*order)
    """,
    wrong=[("reverses the whole sort, so long jobs come first", r"""
    n = int(input())
    jobs = []
    for number in range(1, n + 1):
        u, p = map(int, input().split())
        jobs.append((u, p, number))
    jobs.sort(reverse=True)
    print(*[j[2] for j in jobs])
    """), ("sorts by urgency first and by pages afterwards", r"""
    n = int(input())
    jobs = []
    for number in range(1, n + 1):
        u, p = map(int, input().split())
        jobs.append((u, p, number))
    jobs.sort(key=lambda j: -j[0])
    jobs.sort(key=lambda j: j[1])
    print(*[j[2] for j in jobs])
    """)],
    hints=[
        "You are asked for job numbers. Sorting moves the jobs around, so where do you keep the number?",
        "Jobs (2, 10), (5, 30), (2, 4). The urgent one goes first, then the two with urgency 2, the shorter one before the longer one: 2 3 1.",
        "Job x is printed before job y exactly when its key is smaller. Which key makes a high urgency *small*?",
        "One tuple per job with three parts. Tuples are compared from left to right, just like the three rules.",
        "For each job store (−urgency, pages, number). Sort from small to large. Print the third parts.",
        "Build the list with `jobs.append((-urgency, pages, number))`. After `jobs.sort()` only the printing is left.",
    ],
    proof="Comparing the tuples decides by urgency first, larger urgency being the smaller negative number, then by pages, then by arrival. These are the three rules in their order. Job numbers are unique, so no two keys are equal and the sorted order is the only valid one.",
    complexity="O(n log n) time and O(n) space. Picking the next job by searching all remaining ones takes n²/2 steps: fine for 1,000 jobs, five billion steps for 100,000.",
    failure="Using `reverse=True`. It turns all three rules around, not only the urgency.",
    transfer_q="Jobs with more than 50 pages must now always come last, whatever their urgency. Which part do you add to the key, and at which position?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    #include <tuple>
    #include <vector>

    struct Job {
        int urgency, pages, number;
    };

    int main() {
        int n;
        if (!(std::cin >> n)) return 1;
        std::vector<Job> jobs(static_cast<std::size_t>(n));
        for (int i = 0; i < n; ++i) {
            std::cin >> jobs[i].urgency >> jobs[i].pages;
            jobs[i].number = i + 1;
        }
        // std::sort is not stable, so the job number is part of the comparison.
        // For the falling rule, a and b change places.
        std::sort(jobs.begin(), jobs.end(), [](const Job& a, const Job& b) {
            return std::tie(b.urgency, a.pages, a.number) < std::tie(a.urgency, b.pages, b.number);
        });
        for (int i = 0; i < n; ++i) std::cout << (i ? " " : "") << jobs[i].number;
        std::cout << '\n';
    }
    """,
    rust=r"""
    use std::cmp::Reverse;
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|w| w.parse::<u32>().expect("integer"));
        let n = numbers.next().expect("n") as usize;

        let mut jobs = Vec::with_capacity(n);
        for number in 1..=n {
            let urgency = numbers.next().expect("urgency");
            let pages = numbers.next().expect("pages");
            jobs.push((Reverse(urgency), pages, number)); // Reverse makes only this rule fall
        }
        jobs.sort(); // tuples compare from left to right

        let order: Vec<String> = jobs.iter().map(|job| job.2.to_string()).collect();
        println!("{}", order.join(" "));
    }
    """,
)


def gen_steps(rng, i):
    n = rng.randint(1, 10)
    s, k = rng.randint(-6, 6), rng.randint(0, 9)
    return f"{s} {k} {n}\n{' '.join(str(rng.randint(-14, 14)) for _ in range(n))}\n"


exercise(
    id="B02-E05", slot="guided", title="Exactly k steps", family="exact-steps-line", skill="parity", level=870, minutes=14,
    statement="""
    A game piece stands at position `s` on an endless line of whole numbers. In every turn it **must** move one step to the left or one step to the right. The game lasts exactly `k` turns. The piece may visit the same position several times.

    There are `n` prizes at given positions. A prize can be won if the piece is able to stand on it after the last turn. Count the prizes that can be won. Each prize is judged on its own.
    """,
    input="First line: `s`, `k` and `n`. Second line: the `n` prize positions. Several prizes may share a position.",
    output="The number of prizes that can be won.",
    constraints="1 ≤ n ≤ 100,000, 0 ≤ k ≤ 10^9, all positions lie from −10^9 to 10^9",
    samples=["0 3 6\n-3 -2 -1 0 1 5\n"],
    tests=["5 0 3\n5 4 6\n", "-1 1 3\n-2 -1 0\n", "-3 4 5\n-7 -5 -3 0 2\n", "1000000000 1000000000 3\n0 1 -1000000000\n", "-1000000000 1000000000 2\n0 -999999999\n"],
    gen=gen_steps, n=13,
    solution=r"""
    s, k, n = map(int, input().split())
    wins = 0
    for prize in map(int, input().split()):
        distance = abs(prize - s)
        if distance <= k and (k - distance) % 2 == 0:
            wins += 1
    print(wins)
    """,
    oracle=r"""
    s, k, n = map(int, input().split())
    prizes = list(map(int, input().split()))
    if k <= 12:
        places = {s}
        for _ in range(k):
            places = {p + d for p in places for d in (-1, 1)}
    else:
        places = range(s - k, s + k + 1, 2)
    print(sum(p in places for p in prizes))
    """,
    wrong=[("checks only the distance", r"""
    s, k, n = map(int, input().split())
    print(sum(abs(p - s) <= k for p in map(int, input().split())))
    """), ("compares the parity of the position with k and forgets the start", r"""
    s, k, n = map(int, input().split())
    print(sum(abs(p - s) <= k and p % 2 == k % 2 for p in map(int, input().split())))
    """), ("tests for remainder 1 as in C++, where negative odd numbers give -1", r"""
    import math
    s, k, n = map(int, input().split())
    wins = 0
    for p in map(int, input().split()):
        odd = math.fmod(p - s - k, 2) == 1
        if abs(p - s) <= k and not odd:
            wins += 1
    print(wins)
    """)],
    hints=[
        "The piece may not stand still. What can it do with turns it does not need for the direct way?",
        "Start at 0 with 3 turns. Position 1 works: right, right, left. Position 2 does not, although it is close. Write down all four positions you can end on.",
        "Every turn changes the position by exactly 1, so the parity of the position flips every turn. After k turns it is fixed.",
        "No list of reachable positions is needed. Two conditions on each prize are enough.",
        "For each prize compute the distance to the start. Count it if the distance is at most k and the unused turns can be spent in pairs.",
        "The unused turns are `k - distance`. Going away and coming back costs two of them, so this number has to be even.",
    ],
    proof="Each turn flips the parity of the position, so after k turns the distance to s has the parity of k. It also cannot exceed k. Both conditions are necessary. If both hold, walk straight to the prize and spend the remaining even number of turns on pairs left-right. So they are sufficient.",
    complexity="O(n) time and O(1) space. Tracking all reachable positions turn by turn takes about k² / 2 steps: fine for k = 100, hopeless for k = 10^9.",
    failure="Checking only the distance. With 3 turns the piece can reach position 2 in time, but it is forced to leave again.",
    transfer_q="The piece may now also skip a turn. Which of the two conditions survives?",
    cpp=r"""
    #include <cstdint>
    #include <cstdlib>
    #include <iostream>

    int main() {
        std::int64_t s, k;
        int n;
        if (!(std::cin >> s >> k >> n)) return 1;
        int wins = 0;
        for (int i = 0; i < n; ++i) {
            std::int64_t prize;
            std::cin >> prize;
            // Up to 2e9: it still fits 32 bits, but only just. 64 bits leave room.
            std::int64_t distance = std::llabs(prize - s);
            // k - distance is never negative here, so % 2 cannot give -1.
            if (distance <= k && (k - distance) % 2 == 0) ++wins;
        }
        std::cout << wins << '\n';
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|w| w.parse::<i64>().expect("integer"));
        let s = numbers.next().expect("s");
        let k = numbers.next().expect("k");
        let n = numbers.next().expect("n") as usize;
        let wins = numbers
            .take(n)
            .filter(|prize| {
                let distance = (prize - s).abs();
                distance <= k && (k - distance) % 2 == 0
            })
            .count();
        println!("{wins}");
    }
    """,
)


def gen_drops(rng, i):
    n = rng.randint(1, 7)
    return f"{n} {rng.randint(0, n - 1)}\n"


exercise(
    id="B02-E06", slot="guided", title="Exactly k drops", family="row-with-k-drops", skill="constructive-basic", level=930, minutes=16,
    statement="""
    A row contains each of the numbers 1 to `n` exactly once. A **drop** is a place where a number is directly followed by a smaller one. The row 3 1 2 5 4 has two drops: 3 → 1 and 5 → 4.

    Print any row with exactly `k` drops. If several rows work, each of them is accepted.
    """,
    input="Two integers `n` and `k`.", output="A row of the numbers 1 to `n` with exactly `k` drops, separated by spaces.",
    constraints="1 ≤ n ≤ 1000, 0 ≤ k ≤ n − 1",
    samples=["5 2\n"], tests=["1 0\n", "2 0\n", "2 1\n", "6 5\n", "6 0\n", "7 4\n", "1000 1\n", "1000 998\n"],
    gen=gen_drops, n=10,
    checker=r"""
    def check(inp, out, expected):
        n, k = map(int, inp.split())
        try:
            row = [int(w) for w in out.split()]
        except ValueError:
            return False
        if sorted(row) != list(range(1, n + 1)):
            return False
        return sum(row[i] > row[i + 1] for i in range(n - 1)) == k
    """,
    solution=r"""
    n, k = map(int, input().split())
    row = list(range(k + 1, 0, -1)) + list(range(k + 2, n + 1))
    print(*row)
    """,
    oracle=r"""
    from itertools import permutations
    n, k = map(int, input().split())
    if n <= 7:
        for row in permutations(range(1, n + 1)):
            if sum(a > b for a, b in zip(row, row[1:])) == k:
                print(*row)
                break
    else:
        rising = list(range(1, n - k))
        print(*rising, *sorted(range(n - k, n + 1), reverse=True))
    """,
    wrong=[("turns around k numbers instead of k + 1", r"""
    n, k = map(int, input().split())
    print(*range(k, 0, -1), *range(k + 1, n + 1))
    """), ("swaps k separate neighbour pairs and runs out of room", r"""
    n, k = map(int, input().split())
    row = list(range(1, n + 1))
    for j in range(k):
        a = 2 * j
        if a + 1 < n:
            row[a], row[a + 1] = row[a + 1], row[a]
    print(*row)
    """)],
    hints=[
        "Which row has no drops at all? Which row has the most? You are looking for something in between.",
        "For n = 5 and k = 2, look at 3 2 1 4 5. Count its drops. Where do they stop?",
        "A falling block of m numbers contains exactly m − 1 drops. A rising block contains none.",
        "Two blocks in one list: a falling one and a rising one. Choose them so that the border between them is not a drop.",
        "Print the smallest numbers in falling order until you have k drops. Then print all remaining numbers in rising order.",
        "The falling block starts at `k + 1` and goes down to 1. What is the first number of the rising block?",
    ],
    proof="The block k+1, k, …, 1 has k + 1 numbers and so exactly k drops. The next number, if there is one, is k + 2, which is larger than 1, so the border is a rise. The rest is rising. Every number appears once and the row has exactly k drops. Since k ≤ n − 1, the falling block always fits.",
    complexity="O(n) time and space. Trying all rows takes n! attempts: 5,040 for n = 7, which is good for testing, and over three million for n = 10.",
    failure="Reversing k numbers. That gives k − 1 drops, because drops sit between numbers.",
    transfer_q="Now the first number of the row must be n. For which k is that possible, and how do you build it?",
)


def gen_boxes(rng, i):
    edge = [2**31 - 1, 2**31, 2**16, 2**15, 2**32, 2**33 - 1, 46340, 46341, 10**12, 3037000499, 3037000500, 1, 0]
    q = rng.randint(2, 7)
    rows = []
    for _ in range(q):
        a = rng.choice(edge) if rng.random() < .7 else rng.randint(0, 10**12)
        b = rng.choice(edge) if rng.random() < .7 else rng.randint(0, 10**6)
        rows.append(f"{a * rng.choice((-1, 1))} {b * rng.choice((-1, 1))}")
    return f"{q}\n" + "\n".join(rows) + "\n"


exercise(
    id="B02-E07", slot="guided", title="Which box is big enough", family="smallest-type-for-product", skill="integer-width", level=900, minutes=18,
    statement="""
    A colleague translates a Python program to C++ and Rust. For each multiplication in it, you must name the smallest standard box that can hold the exact product.

    - `i32` holds −2^31 to 2^31 − 1,
    - `i64` holds −2^63 to 2^63 − 1,
    - `wide` stands for anything outside of that.

    You are given `q` pairs of factors. Name the box for each product.
    """,
    input="First line: `q`. Then `q` lines with two integers `a` and `b`.", output="`q` lines, each `i32`, `i64` or `wide`.",
    constraints="1 ≤ q ≤ 1000, −10^12 ≤ a, b ≤ 10^12",
    samples=["4\n50000 50000\n-3 7\n10000000000 10000000000\n46340 46340\n"],
    tests=["2\n65536 32768\n-65536 32768\n", "2\n4294967296 2147483648\n-4294967296 2147483648\n", "2\n0 -1000000000000\n1 2147483648\n",
           "3\n-46341 46341\n3037000499 3037000499\n3037000500 -3037000500\n", "1\n-1000000000000 -1000000000000\n"],
    gen=gen_boxes, n=10,
    solution=r"""
    q = int(input())
    for _ in range(q):
        a, b = map(int, input().split())
        product = a * b
        if -2**31 <= product <= 2**31 - 1:
            print("i32")
        elif -2**63 <= product <= 2**63 - 1:
            print("i64")
        else:
            print("wide")
    """,
    oracle=r"""
    q = int(input())
    for _ in range(q):
        a, b = map(int, input().split())
        p = a * b
        bits = (p if p >= 0 else -p - 1).bit_length() + 1
        print("i32" if bits <= 32 else "i64" if bits <= 64 else "wide")
    """,
    wrong=[("treats both ends of the range alike", r"""
    q = int(input())
    for _ in range(q):
        a, b = map(int, input().split())
        p = abs(a * b)
        print("i32" if p < 2**31 else "i64" if p < 2**63 else "wide")
    """), ("looks at the factors instead of the product", r"""
    q = int(input())
    for _ in range(q):
        a, b = map(int, input().split())
        big = max(abs(a), abs(b))
        print("i32" if big < 2**31 else "i64" if big < 2**63 else "wide")
    """), ("allows the upper limit 2^31 itself", r"""
    q = int(input())
    for _ in range(q):
        a, b = map(int, input().split())
        p = a * b
        print("i32" if -2**31 <= p <= 2**31 else "i64" if -2**63 <= p <= 2**63 else "wide")
    """)],
    hints=[
        "The question is about the exact product, not about the factors. Two small factors can have a large product.",
        "50000 · 50000 = 2,500,000,000. The largest 32-bit value is 2,147,483,647. So the answer is `i64`, although both factors are tiny.",
        "The ranges are not symmetric. −2^31 fits into 32 bits, +2^31 does not.",
        "Python integers hold the exact product. In C++ or Rust you need a type wider than 64 bits for this step, or a checked multiplication.",
        "Compute the product. Test it against the 32-bit range, then against the 64-bit range. If neither fits, answer `wide`.",
        "The first test is `-2**31 <= product <= 2**31 - 1`. In Python, `-2**31` means −(2^31), which is what you want.",
    ],
    proof="The exact product is computed without loss, because Python integers grow. The program tests the smaller range first, so it names the smallest box that contains the product. Both limits are included exactly as given in the statement.",
    complexity="O(q) time, O(1) space. The largest product is 10^24. That needs 81 bits, so the C++ version uses `__int128` and the Rust version `i128`.",
    failure="Testing `abs(product) < 2**31`. It rejects −2^31, which fits. In C++ the more common failure is computing the product in 64 bits and then testing a value that is already damaged.",
    transfer_q="Your target has no 128-bit type. How can you decide whether a · b fits into 64 bits using a division instead of a multiplication?",
    cpp=r"""
    #include <cstdint>
    #include <iostream>
    #include <limits>

    template <typename T>
    bool fits(__int128 x) {
        return x >= std::numeric_limits<T>::min() && x <= std::numeric_limits<T>::max();
    }

    int main() {
        int q;
        if (!(std::cin >> q)) return 1;
        while (q-- > 0) {
            std::int64_t a, b;
            std::cin >> a >> b;
            // Widen one factor first. Casting the finished product would be too late.
            __int128 product = static_cast<__int128>(a) * b;
            if (fits<std::int32_t>(product)) std::cout << "i32\n";
            else if (fits<std::int64_t>(product)) std::cout << "i64\n";
            else std::cout << "wide\n";
        }
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn smallest_box(a: i64, b: i64) -> &'static str {
        // checked_mul gives None when the product leaves the i64 range.
        match a.checked_mul(b) {
            Some(product) if i32::try_from(product).is_ok() => "i32",
            Some(_) => "i64",
            None => "wide",
        }
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|w| w.parse::<i64>().expect("integer"));
        let q = numbers.next().expect("q");
        for _ in 0..q {
            let a = numbers.next().expect("a");
            let b = numbers.next().expect("b");
            println!("{}", smallest_box(a, b));
        }
    }
    """,
)


def gen_budget(rng, i):
    shape = ("single", "pairs", "triples")[i % 3]
    return f"{shape} {rng.randint(1, 6)} {rng.randint(1, 10 ** rng.randint(1, 4))}\n"


exercise(
    id="B02-E08", slot="guided", title="The largest size you can afford", family="largest-n-in-budget", skill="work-estimate", level=960, minutes=18,
    statement="""
    A program has one of three shapes. For an input of size `n`, its inner line runs

    - `single`: n times,
    - `pairs`: once for every pair of different items, so n(n − 1)/2 times,
    - `triples`: once for every group of three different items, so n(n − 1)(n − 2)/6 times.

    Every run of the inner line costs `c` steps. You can afford `b` steps in total. Find the largest `n` that stays within the budget.
    """,
    input="One line: the shape, then the integers `c` and `b`.", output="The largest affordable `n`.",
    constraints="1 ≤ c ≤ 10^9, 1 ≤ b ≤ 10^9. Your own program has one second.",
    samples=["pairs 1 10\n", "single 3 10\n"],
    tests=["triples 1 10\n", "pairs 5 4\n", "triples 7 6\n", "single 9 8\n", "single 1 1000000000\n", "pairs 1 1000000000\n", "triples 1 1000000000\n", "pairs 2 11\n", "pairs 2 12\n"],
    gen=gen_budget, n=12,
    solution=r"""
    shape, c, b = input().split()
    turns = int(b) // int(c)

    if shape == "single":
        print(turns)
    else:
        def needed(n):
            if shape == "pairs":
                return n * (n - 1) // 2
            return n * (n - 1) * (n - 2) // 6

        n = 1
        while needed(n + 1) <= turns:
            n += 1
        print(n)
    """,
    oracle=r"""
    shape, c, b = input().split()
    c, b = int(c), int(b)
    size = {"single": 1, "pairs": 2, "triples": 3}[shape]

    def cost(n):
        ways = 1
        for j in range(size):
            ways = ways * (n - j) // (j + 1)
        return ways * c

    low, high = 0, 2 * 10**9
    while low < high:
        mid = (low + high + 1) // 2
        if cost(mid) <= b:
            low = mid
        else:
            high = mid - 1
    print(low)
    """,
    wrong=[("tries every n even for a single loop", r"""
    shape, c, b = input().split()
    c, b = int(c), int(b)
    k = {"single": 1, "pairs": 2, "triples": 3}[shape]
    def turns(n):
        if k == 1:
            return n
        if k == 2:
            return n * (n - 1) // 2
        return n * (n - 1) * (n - 2) // 6
    n = 0
    while turns(n + 1) * c <= b:
        n += 1
    print(n)
    """), ("uses n squared and n cubed", r"""
    shape, c, b = input().split()
    turns = int(b) // int(c)
    k = {"single": 1, "pairs": 2, "triples": 3}[shape]
    if k == 1:
        print(turns)
    else:
        n = 0
        while (n + 1) ** k <= turns:
            n += 1
        print(n)
    """)],
    hints=[
        "First find out how many runs of the inner line you can afford. The cost c only matters there.",
        "Shape `pairs`, c = 1, b = 10. Sizes 1, 2, 3, 4, 5 have 0, 1, 3, 6, 10 pairs. Size 6 has 15. So the answer is 5.",
        "A larger n never costs less. So you can go up until the *next* size would be too expensive.",
        "A plain counter is enough. But estimate how far it has to count for each shape when b is 10^9.",
        "Compute turns = b // c. For `single` that is already the answer. For the other shapes raise n while size n + 1 still fits.",
        "For `pairs` the counter stops near √(2 · 10^9), about 44,721. For `triples` near 1,818. For `single` it would count to a billion, so do not loop there.",
    ],
    proof="A size n is affordable exactly when turns(n) · c ≤ b, which means turns(n) ≤ b // c. The number of turns never falls as n grows, so all sizes up to some limit fit and none beyond. The loop stops at that limit. For `single` the limit is b // c itself. Sizes with zero turns are always affordable.",
    complexity="At most about 44,721 loop turns for `pairs` and 1,818 for `triples`, O(1) for `single`. A counting loop for `single` would need 10^9 turns.",
    failure="Treating all shapes with the same loop. The direct loop is good enough for two shapes and far too slow for the third. That is what the estimate tells you.",
    transfer_q="A fourth shape halves the problem each turn, so size n costs about log₂ n turns. What happens to the largest affordable n for b = 100?",
)


def gen_tanks(rng, i):
    n = rng.randint(1, 6)
    return f"{n} {rng.randint(0, 8)}\n{' '.join(str(rng.choice((0, 0, 1, 2, 5))) for _ in range(n))}\n"


exercise(
    id="B02-E09", slot="debug", title="Water that travels too fast", family="simultaneous-shift", skill="simulation", level=900, minutes=16,
    statement="""
    Tanks stand in a row. Every minute, each tank that holds at least one litre **at the start of the minute** sends one litre to its right neighbour. All tanks do this at the same time. The last tank sends its litre down a drain.

    The program should print the contents after `m` minutes. With 1 litre in the first tank and three empty tanks it already fails after one minute: the litre is gone. Find the reason and repair the program.
    """,
    input="First line: the number of tanks `n` and the minutes `m`. Second line: the litres in each tank.",
    output="The litres in each tank after `m` minutes, separated by spaces.",
    constraints="1 ≤ n ≤ 100, 0 ≤ m ≤ 1000, 0 ≤ litres ≤ 10^6",
    samples=["4 1\n1 0 0 0\n", "3 2\n2 0 3\n"],
    tests=["1 0\n5\n", "1 3\n2\n", "3 5\n0 0 0\n", "4 3\n1 1 1 1\n", "5 1000\n900 0 0 0 200\n"],
    gen=gen_tanks, n=12,
    starter=r"""
    n, m = map(int, input().split())
    water = list(map(int, input().split()))
    for minute in range(m):
        for i in range(n):
            if water[i] > 0:
                water[i] -= 1
                if i + 1 < n:
                    water[i + 1] += 1
    print(*water)
    """,
    solution=r"""
    n, m = map(int, input().split())
    water = list(map(int, input().split()))
    for minute in range(m):
        sends = [litres > 0 for litres in water]
        for i in range(n):
            if sends[i]:
                water[i] -= 1
                if i + 1 < n:
                    water[i + 1] += 1
    print(*water)
    """,
    oracle=r"""
    n, m = map(int, input().split())
    water = list(map(int, input().split()))
    # sent[t] = litres the current tank has passed on during the first t minutes
    before = [0] * (m + 1)
    result = []
    for start in water:
        sent = [0] * (m + 1)
        for t in range(1, m + 1):
            arrived = start + before[t - 1]
            sent[t] = min(sent[t - 1] + 1, arrived)
        result.append(start + before[m] - sent[m])
        before = sent
    print(*result)
    """,
    wrong=[("pushes the change to the end of the tank loop but still reads new values", r"""
    n, m = map(int, input().split())
    water = list(map(int, input().split()))
    for minute in range(m):
        gain = [0] * (n + 1)
        for i in range(n):
            if water[i] + gain[i] > 0:
                gain[i] -= 1
                gain[i + 1] += 1
        water = [w + g for w, g in zip(water, gain)]
    print(*water)
    """), ("skips the neighbour of a tank that has just sent", r"""
    n, m = map(int, input().split())
    water = list(map(int, input().split()))
    for minute in range(m):
        i = 0
        while i < n:
            if water[i] > 0:
                water[i] -= 1
                if i + 1 < n:
                    water[i + 1] += 1
                i += 1
            i += 1
    print(*water)
    """)],
    hints=[
        "“At the same time” is the important phrase. Which value does the program read for the second tank: the one from the start of the minute or a newer one?",
        "Tanks 1 0 0 0, one minute. Print the list after every single `i`. The litre moves four times.",
        "The decision to send depends only on the contents at the start of the minute.",
        "Remember all decisions before you change anything. A list of n yes/no values is enough.",
        "In each minute: first note which tanks hold water. Then move the litres for exactly those tanks.",
        "Before the inner loop add `sends = [litres > 0 for litres in water]` and use it in the `if`.",
    ],
    proof="All decisions of a minute are recorded before any tank changes, so each uses the contents at the start of the minute, as the rule demands. Then every sending tank loses one litre and its neighbour gains one, in any order, because additions do not influence decisions any more. By repetition the state is right after each minute.",
    complexity="O(n·m) time, at most 100,000 tank updates here, so the direct simulation is enough. O(n) extra space for the decisions.",
    failure="Changing the list while it is still being read for decisions. Going from right to left also repairs this rule, but only because water flows one way.",
    transfer_q="Tanks now send one litre to *both* neighbours if they hold at least two. Does going from right to left still work?",
)


def gen_avg(rng, i):
    n = rng.randint(1, 8)
    top = 10**9 if i % 2 else 50
    return f"{n}\n{' '.join(str(rng.randint(top // 2, top)) for _ in range(n))}\n"


exercise(
    id="B02-E10", slot="debug", title="The average that went negative", family="sum-width-average", skill="integer-width", level=890, minutes=14,
    statement="""
    A company measures how many bytes each of its servers sends per minute. A C++ program computed the average, rounded down. For three busy servers it reported a **negative** average.

    Below is a line-by-line copy in Python. The helper `i32` shows what a C++ `int` typically keeps after each step. Find the step that breaks, and repair it by giving that value a wider box. Do not reorder the calculation.
    """,
    input="First line: `n`. Second line: `n` integers.", output="The average, rounded down to a whole number.",
    constraints="1 ≤ n ≤ 100,000, 0 ≤ value ≤ 10^9",
    samples=["3\n900000000 800000000 700000000\n", "2\n5 8\n"],
    tests=["1\n0\n", "1\n1000000000\n", "3\n1 1 0\n", "2\n1000000000 1000000000\n", "5\n1000000000 1000000000 1000000000 1000000000 999999999\n",
           "3\n715827882 715827882 715827884\n", "3\n715827883 715827882 715827882\n"],
    gen=gen_avg, n=10,
    starter=r"""
    def i32(x):
        return (x + 2**31) % 2**32 - 2**31


    n = int(input())
    values = list(map(int, input().split()))
    total = i32(0)
    for value in values:
        total = i32(total + value)
    average = i32(total // n)
    print(average)
    """,
    solution=r"""
    def i32(x):
        return (x + 2**31) % 2**32 - 2**31


    def i64(x):
        return (x + 2**63) % 2**64 - 2**63


    n = int(input())
    values = list(map(int, input().split()))
    total = i64(0)
    for value in values:
        total = i64(total + value)
    average = i32(total // n)
    print(average)
    """,
    oracle=r"""
    n = int(input())
    whole = rest = 0
    for value in map(int, input().split()):
        whole += value // n
        rest += value % n
        if rest >= n:
            rest -= n
            whole += 1
    print(whole)
    """,
    wrong=[("widens the total only after it has been damaged", r"""
    def i32(x):
        return (x + 2**31) % 2**32 - 2**31
    n = int(input())
    values = list(map(int, input().split()))
    total = 0
    for value in values:
        total = i32(total + value)
    wide_total = total
    print(wide_total // n)
    """), ("hides the sign with abs", r"""
    def i32(x):
        return (x + 2**31) % 2**32 - 2**31
    n = int(input())
    values = list(map(int, input().split()))
    total = 0
    for value in values:
        total = i32(total + value)
    print(abs(total) // n)
    """), ("adds rounded averages instead", r"""
    n = int(input())
    values = list(map(int, input().split()))
    print(sum(value // n for value in values))
    """)],
    hints=[
        "Which of the numbers in the program can become the largest: a value, the total or the average?",
        "Add the first two sample values: 1,700,000,000. Add the third: 2,400,000,000. Compare with the largest 32-bit value, 2,147,483,647.",
        "The average is never larger than the largest value. The total can be n times as large.",
        "Only one variable needs a wider box. 64 bits hold a total of up to about 9.2 · 10^18.",
        "Write a helper `i64` like `i32`, with 63 and 64 as exponents. Use it for every step of the total. Keep the rest.",
        "The important line becomes `total = i64(total + value)`. In C++ that is `long long total = 0;` before the loop.",
    ],
    proof="With at most 100,000 values of at most 10^9 the total never exceeds 10^14, which is below 2^63, so the 64-bit total is exact after every addition. The average lies between 0 and 10^9 and fits into 32 bits. All stored values are therefore exact.",
    complexity="O(n) time, O(1) extra space. The repair costs four more bytes.",
    failure="Converting the finished 32-bit total to 64 bits. The information is already lost, and a wider box cannot bring it back.",
    transfer_q="Values can now be as large as 10^18. Is a 64-bit total still safe for ten values? How does adding quotients and remainders separately help?",
)


def gen_strip(rng, i):
    parts = [rng.choice(("..", "..", ".", "#", "#", "....", "...")) for _ in range(rng.randint(1, 6))]
    return "".join(parts) + "\n"


exercise(
    id="B02-E11", slot="contrast", title="Break the tile planner", family="strip-tiling-runs", skill="parity", level=880, minutes=14,
    statement="""
    A narrow corridor is one cell wide. Free cells are written as `.` and pillars as `#`. Tiles cover exactly two neighbouring free cells. They cannot be cut, cannot overlap and cannot cover a pillar. Can **all** free cells be covered?

    The flawed program only checks whether the number of free cells is even. Supply a legal corridor where it answers wrongly, then write a correct version. A corridor without free cells counts as covered.
    """,
    input="One line of `.` and `#`.", output="`YES` or `NO`.", constraints="1 to 1000 characters",
    samples=["..#....\n", "...\n"], tests=[".#.\n", "#\n", "##..##\n", "...#.#..\n", ".\n", "#...#...#\n", ".." * 500 + "\n"],
    gen=gen_strip, n=12,
    flawed=r"""
    corridor = input().strip()
    free = corridor.count(".")
    print("YES" if free % 2 == 0 else "NO")
    """,
    valid=r"""
    text = input().strip()
    ok = 1 <= len(text) <= 1000 and set(text) <= {".", "#"}
    print("valid" if ok else "invalid: use 1 to 1000 characters, only . and #")
    """,
    solution=r"""
    corridor = input().strip()
    possible = True
    run = 0
    for cell in corridor + "#":
        if cell == ".":
            run += 1
        else:
            if run % 2 != 0:
                possible = False
            run = 0
    print("YES" if possible else "NO")
    """,
    oracle=r"""
    s = input().strip()
    n = len(s)
    done = [False] * (n + 1)
    done[0] = True
    for i in range(1, n + 1):
        if s[i - 1] == "#":
            done[i] = done[i - 1]
        elif i >= 2 and s[i - 2] == ".":
            done[i] = done[i - 2]
    print("YES" if done[n] else "NO")
    """,
    wrong=[("counts all free cells together", r"""
    s = input().strip()
    print("NO" if s.count(".") % 2 else "YES")
    """), ("forgets the stretch after the last pillar", r"""
    s = input().strip()
    ok = True
    run = 0
    for c in s:
        if c == ".":
            run += 1
        else:
            if run % 2:
                ok = False
            run = 0
    print("YES" if ok else "NO")
    """)],
    hints=[
        "When the number of free cells is odd, the answer is surely NO. Is an even number enough for YES?",
        "Draw the smallest corridor with two free cells that are not neighbours.",
        "A tile never crosses a pillar. So every stretch between pillars has to be solved on its own.",
        "One counter for the current stretch is enough. It restarts at every pillar.",
        "Walk through the corridor and measure each stretch of free cells. If any stretch is odd, answer NO. Treat the end of the corridor like a pillar.",
        "To break the program, put one free cell on each side of a pillar. To repair it, loop over `corridor + \"#\"` and test `run % 2` at each `#`.",
    ],
    proof="Every tile lies inside one stretch, because it cannot cross a pillar. It covers two cells of that stretch, so an odd stretch can never be covered completely. An even stretch can be covered by pairs from left to right. So the answer is YES exactly when all stretches are even.",
    complexity="O(n) time and O(1) extra space.",
    failure="Taking a necessary condition for a sufficient one. An even total is required, but two odd stretches also add up to an even total.",
    transfer_q="Now you may also use a few single-cell tiles. How many do you need at least?",
)


def gen_race(rng, i):
    n = rng.randint(2, 7)
    return f"{n}\n{' '.join(str(rng.randint(1, 6)) for _ in range(n))}\n"


exercise(
    id="B02-E12", slot="contrast", title="Break the podium program", family="best-two-demotion", skill="argmin-ties", level=910, minutes=14,
    statement="""
    A race has `n` lanes. The lowest time wins. If times are equal, the lower lane number is ranked higher. The program should print the lanes of the winner and of the runner-up.

    Its author tested only races that lane 1 wins. Supply a legal race where the flawed program prints something wrong. Then write a version that goes through the times once, without sorting.
    """,
    input="First line: `n`. Second line: `n` times.", output="Two lane numbers: winner and runner-up.",
    constraints="2 ≤ n ≤ 100,000, 1 ≤ time ≤ 10^9",
    samples=["4\n10 14 12 15\n"], tests=["2\n5 3\n", "2\n3 3\n", "3\n3 2 1\n", "4\n7 7 7 7\n", "5\n9 4 8 4 1\n", "3\n5 1 5\n", "4\n1 9 9 2\n"],
    gen=gen_race, n=12,
    flawed=r"""
    n = int(input())
    time = list(map(int, input().split()))
    first = 0
    second = 1
    for lane in range(1, n):
        if time[lane] < time[first]:
            first = lane
        elif time[lane] < time[second]:
            second = lane
    print(first + 1, second + 1)
    """,
    valid=r"""
    n = int(input())
    t = list(map(int, input().split()))
    ok = 2 <= n <= 100000 and len(t) == n and all(1 <= x <= 10**9 for x in t)
    print("valid" if ok else "invalid: need n >= 2 and n times from 1 to 10^9")
    """,
    solution=r"""
    n = int(input())
    time = list(map(int, input().split()))
    first, second = 0, 1
    if time[1] < time[0]:
        first, second = 1, 0
    for lane in range(2, n):
        if time[lane] < time[first]:
            second = first
            first = lane
        elif time[lane] < time[second]:
            second = lane
    print(first + 1, second + 1)
    """,
    oracle=r"""
    n = int(input())
    t = list(map(int, input().split()))
    ranking = sorted((x, lane) for lane, x in enumerate(t, 1))
    print(ranking[0][1], ranking[1][1])
    """,
    wrong=[("never moves the old winner down", r"""
    n = int(input())
    t = list(map(int, input().split()))
    first, second = (0, 1) if t[0] <= t[1] else (1, 0)
    for i in range(2, n):
        if t[i] < t[first]:
            first = i
        elif t[i] < t[second]:
            second = i
    print(first + 1, second + 1)
    """), ("looks for a second time that is strictly larger", r"""
    n = int(input())
    t = list(map(int, input().split()))
    first = t.index(min(t))
    rest = [x for x in t if x > t[first]]
    second = t.index(min(rest)) if rest else first
    print(first + 1, second + 1)
    """)],
    hints=[
        "When a new winner appears, what happens to the lane that was winning until then?",
        "Two lanes with times 5 and 3. Follow the flawed program by hand. It names the same lane twice.",
        "After each lane, `first` and `second` must be the best two *different* lanes so far, in this order.",
        "Two remembered positions are enough. Get them right for lanes 1 and 2 before the loop starts.",
        "If the new time beats the winner, the winner becomes runner-up and the new lane wins. Otherwise compare it with the runner-up only.",
        "In the first branch, `second = first` must happen before `first = lane`. The other order loses the old winner.",
    ],
    proof="After the first two lanes the pair is right. For a new lane there are three cases. It beats the winner: then the old winner is second, since it was at least as good as every other lane. It beats only the runner-up: it takes second place. Otherwise nothing changes. Strict comparison leaves equal times with the lower lane.",
    complexity="O(n) time and O(1) extra space. Sorting takes O(n log n), which is no problem for 100,000 lanes. The single pass also works when times arrive one by one.",
    failure="Overwriting the winner without moving it to second place. Tests in which the first lane wins never reach that branch.",
    transfer_q="You need the best three lanes. Which moves are necessary when a new winner arrives, and in which order?",
)

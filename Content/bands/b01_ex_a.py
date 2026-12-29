from authoring import exercise


def _shelves(rng, i):
    t = rng.randint(1, 5)
    rows = []
    for _ in range(t):
        k = rng.randint(0, 4)
        rows.append(" ".join(str(v) for v in [k] + [rng.randint(-9, 20) for _ in range(k)]))
    return f"{t}\n" + "\n".join(rows) + "\n"


exercise(
    id="B01-E02", slot="guided", title="Shelf report", family="b01-case-report", skill="io-contract", level=600, minutes=12,
    statement="""
    A warehouse sends one line per shelf. The line starts with the number of entries for this shelf, and the entries follow on the same line. An entry is the number of boxes added. It is negative when boxes were taken away.

    Write one report line per shelf in exactly this form: the word `Shelf`, a space, the number of the shelf counted from 1, a colon, a space, and the sum of its entries.
    """,
    input="First line `t`, the number of shelves. Then `t` lines: first `k`, then `k` integers, all separated by spaces.",
    output="`t` lines of the form `Shelf 1: 12`.",
    constraints="1 ≤ t ≤ 100, 0 ≤ k ≤ 1000, −10^9 ≤ entry ≤ 10^9. A shelf with `k = 0` has the sum 0.",
    samples=["3\n2 5 7\n0\n3 4 -1 -10\n"],
    tests=["1\n0\n", "1\n1 -5\n", "2\n1 1\n1 1\n", "2\n3 1000000000 1000000000 1000000000\n3 -1000000000 -1000000000 -1000000000\n", "4\n1 2\n2 3 4\n3 5 6 7\n4 8 9 10 11\n"],
    gen=_shelves, n=10,
    solution="""
    t = int(input())
    for shelf in range(1, t + 1):
        numbers = list(map(int, input().split()))
        entries = numbers[1:]
        print(f"Shelf {shelf}: {sum(entries)}")
    """,
    oracle="""
    import sys
    data = sys.stdin.read().split()
    at = 1
    report = []
    for _ in range(int(data[0])):
        left = int(data[at])
        at += 1
        total = 0
        while left:
            total += int(data[at])
            at += 1
            left -= 1
        report.append("Shelf " + str(len(report) + 1) + ": " + str(total))
    print("\\n".join(report))
    """,
    wrong=[("adds the number of entries to the sum", """
    t = int(input())
    for shelf in range(1, t + 1):
        numbers = list(map(int, input().split()))
        print(f"Shelf {shelf}: {sum(numbers)}")
    """), ("numbers the shelves from 0", """
    t = int(input())
    for shelf in range(t):
        numbers = list(map(int, input().split()))
        print(f"Shelf {shelf}: {sum(numbers[1:])}")
    """), ("puts a space before the colon", """
    t = int(input())
    for shelf in range(1, t + 1):
        numbers = list(map(int, input().split()))
        print("Shelf", shelf, ":", sum(numbers[1:]))
    """)],
    hints=[
        "Take one line of the input and say what each number on it means. The first one plays a different part from the rest.",
        "The line `2 5 7` gives the sum 12, not 14. The 2 only announces how many entries follow.",
        "Shelf number i belongs to line i after the first line. Exactly one report line is written for each shelf line.",
        "A list for the numbers of the current line is enough. `numbers[1:]` is the list without its first item.",
        "Read t. Repeat t times: read the line, drop the first number, add up the rest, print the report line.",
        "`print(f\"Shelf {shelf}: {total}\")` builds the line. The f before the quotes allows names in curly brackets.",
    ],
    proof="Each turn reads exactly one shelf line. After removing the leading count, the remaining numbers are precisely the entries, so their sum is right, and it is 0 for an empty list. The counter runs from 1 to t, so each line gets the right shelf number.",
    complexity="O(T) time for T numbers in total. A sum can reach 10^12 in size, which needs 64-bit integers in C++ and Rust.",
    failure="Adding up the whole line, including the leading count. The result is then too large by exactly the number of entries.",
    transfer_q="The entries of a shelf may now be spread over several lines. Why does reading line by line fail, and what do you do instead?",
    cpp=r"""
    #include <iostream>
    int main() {
        int t = 0;
        if (!(std::cin >> t)) return 1;
        for (int shelf = 1; shelf <= t; ++shelf) {
            int k = 0;
            std::cin >> k;
            long long total = 0;
            for (int i = 0; i < k; ++i) {
                long long entry = 0;
                std::cin >> entry;
                total += entry;
            }
            std::cout << "Shelf " << shelf << ": " << total << '\n';
        }
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_whitespace().map(|w| w.parse::<i64>().expect("integer"));
        let t = numbers.next().expect("number of shelves");
        for shelf in 1..=t {
            let k = numbers.next().expect("number of entries") as usize;
            let total: i64 = numbers.by_ref().take(k).sum();
            println!("Shelf {shelf}: {total}");
        }
    }
    """,
)

exercise(
    id="B01-E03", slot="guided", title="The station clock on another planet", family="b01-day-and-hour", skill="integer-division", level=700, minutes=12,
    statement="""
    On a research station a day has `m` hours, numbered from 0 to m − 1. The clock on the wall shows day 0 and hour `h`. A log entry was written `d` hours later. If `d` is negative, it was written earlier.

    Print the day and the hour of the entry. Days before day 0 have the numbers −1, −2 and so on.
    """,
    input="Three integers `h`, `d` and `m` on one line.",
    output="Two integers separated by a space: day and hour.",
    constraints="1 ≤ m ≤ 10^9, 0 ≤ h < m, −10^12 ≤ d ≤ 10^12",
    samples=["22 5 24\n", "3 -5 24\n"],
    tests=["0 0 1\n", "0 -1 24\n", "0 -24 24\n", "0 -25 24\n", "23 1 24\n", "5 -5 10\n", "0 -7 1\n", "999999999 1000000000000 1000000000\n", "0 -1000000000000 999999999\n"],
    gen=lambda rng, i: (lambda m: f"{rng.randrange(m)} {rng.randint(-40, 40)} {m}\n")(rng.randint(1, 12)), n=11,
    solution="""
    h, d, m = map(int, input().split())
    moment = h + d
    print(moment // m, moment % m)
    """,
    oracle="""
    h, d, m = map(int, input().split())
    hour, day = h + d, 0
    jump = m
    while jump <= abs(hour):
        jump *= 2
    while jump >= m:
        while hour >= jump:
            hour -= jump
            day += jump // m
        while hour < 0 and hour + jump <= 0:
            hour += jump
            day -= jump // m
        jump //= 2
    if hour < 0:
        hour += m
        day -= 1
    print(day, hour)
    """,
    wrong=[("cuts towards zero instead of rounding down", """
    h, d, m = map(int, input().split())
    moment = h + d
    day = abs(moment) // m
    if moment < 0:
        day = -day
    print(day, moment % m)
    """), ("treats the remainder like C++ does", """
    h, d, m = map(int, input().split())
    moment = h + d
    hour = abs(moment) % m
    if moment < 0:
        hour = -hour
    print((moment - hour) // m, hour)
    """), ("goes back a day even when the hour is exactly 0", """
    h, d, m = map(int, input().split())
    moment = h + d
    if moment < 0:
        print(moment // m if moment % m else moment // m - 1, moment % m)
    else:
        print(moment // m, moment % m)
    """)],
    hints=[
        "Imagine one long line of hours, with hour 0 of day 0 in the middle. Where on this line is the entry?",
        "With 24 hours, hour 3 and five hours back you are at −2. That is hour 22 of day −1.",
        "If the place on the line is x, then x = day · m + hour, and the hour lies between 0 and m − 1. Only one pair fits.",
        "Three numbers and no loop. The distance can be a trillion hours, so walking hour by hour takes far too long.",
        "Add h and d. The day is the quotient rounded down, and the hour is the remainder that is not negative.",
        "In Python, `//` and `%` already follow this rule. In C++ and Rust you have to correct the result for negative values.",
    ],
    proof="Let x = h + d. Python's floor quotient q and remainder r satisfy x = q·m + r with 0 ≤ r < m. So the entry lies r hours after the start of day q, and r is a valid hour. No other pair satisfies both conditions.",
    complexity="O(1) time and space, assuming the values fit into 64 bits.",
    failure="Translating the formula into C++ or Rust unchanged. There −2 / 24 is 0 and −2 % 24 is −2, so day 0 and an impossible hour come out.",
    transfer_q="The station numbers its hours from 1 to m, not from 0. Where do you subtract 1, and where do you add it back?",
    cpp=r"""
    #include <iostream>
    int main() {
        long long h, d, m;
        if (!(std::cin >> h >> d >> m)) return 1;
        const long long moment = h + d;
        long long day = moment / m, hour = moment % m;  // cut towards zero
        if (hour < 0) {                                 // move down to the floor
            hour += m;
            --day;
        }
        std::cout << day << ' ' << hour << '\n';
    }
    """,
    rust=r"""
    use std::io;

    fn main() {
        let mut line = String::new();
        io::stdin().read_line(&mut line).expect("input");
        let v: Vec<i64> = line.split_whitespace().map(|w| w.parse().expect("integer")).collect();
        let (h, d, m) = (v[0], v[1], v[2]);
        let moment = h + d;
        // m is positive, so the euclidean pair is the floor pair.
        println!("{} {}", moment.div_euclid(m), moment.rem_euclid(m));
    }
    """,
)


def _bookings(rng, i):
    def one():
        a = rng.randint(0, 10)
        return a, a + rng.randint(1, 5)
    (a, b), (c, d) = one(), one()
    return f"{a} {b}\n{c} {d}\n"


exercise(
    id="B01-E04", slot="guided", title="One room, two bookings", family="b01-booking-clash", skill="boolean-logic", level=700, minutes=12,
    statement="""
    Two groups want to use the same music room on the same day. Each booking has a start and an end in minutes after midnight. A group uses the room from its start up to its end, but at the end minute itself the room is free again. So one group may start exactly when the other one leaves.

    Print `clash` if there is a minute in which both groups would be in the room. Otherwise print `fine`.
    """,
    input="Two lines with two integers each: start and end of the first booking, then start and end of the second.",
    output="`clash` or `fine`.",
    constraints="0 ≤ start < end ≤ 1440 for each booking.",
    samples=["600 660\n630 700\n", "600 660\n660 720\n"],
    tests=["660 720\n600 660\n", "0 1440\n700 701\n", "700 701\n0 1440\n", "10 20\n10 20\n", "10 20\n30 40\n", "30 40\n10 20\n", "10 20\n19 25\n", "10 20\n20 21\n", "5 9\n1 6\n"],
    gen=_bookings, n=10,
    solution="""
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    if a < d and c < b:
        print("clash")
    else:
        print("fine")
    """,
    oracle="""
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    shared = set(range(a, b)) & set(range(c, d))
    print("clash" if shared else "fine")
    """,
    wrong=[("counts a change of groups as a clash", """
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    print("clash" if a <= d and c <= b else "fine")
    """), ("checks only whether the second start lies in the first booking", """
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    print("clash" if a <= c and c < b else "fine")
    """), ("joins the two parts with or", """
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    print("clash" if a < d or c < b else "fine")
    """)],
    hints=[
        "When is there certainly *no* clash? Describe that first. It is easier.",
        "600–660 and 660–720 are fine. 600–660 and 659–720 clash in one minute. Also try one booking inside the other.",
        "There is no clash exactly when one group has left before the other one comes: b ≤ c or d ≤ a.",
        "Four numbers and one condition. You do not need to go through the minutes.",
        "Write the condition for \"fine\". Then form its opposite: flip both parts and turn or into and.",
        "The opposite of `d <= a` is `a < d`. The second part looks the same, with the other two names.",
    ],
    proof="The bookings share no minute exactly if one ends before or when the other begins, so b ≤ c or d ≤ a. By De Morgan the opposite is c < b and a < d. If both hold, the minute max(a, c) lies in both bookings, so there really is a clash.",
    complexity="O(1) time and space.",
    failure="Listing the ways of overlapping and forgetting one, usually the case where one booking lies completely inside the other.",
    transfer_q="After each group, 10 minutes are needed for cleaning. Which of the two comparisons change, and by how much?",
)


def _stuck(rng, i):
    alphabet = ["ab", "aé ", "xyz", "nnn!", "o o"][i % 5]
    return "".join(rng.choice(alphabet) * rng.choice([1, 1, 2, 3, 4]) for _ in range(rng.randint(1, 7))).strip() + "\n"


exercise(
    id="B01-E05", slot="guided", title="The sticky keyboard", family="b01-sticky-keys", skill="string-walk", level=750, minutes=12,
    statement="""
    On an old keyboard the keys stick, and sometimes a letter appears far too often: `helllllo`. Since many words contain double letters, a repair program should leave two equal characters next to each other and remove every further one.

    So if a character appears three or more times in a row, exactly two of them remain. This applies to all characters, including spaces and punctuation. Capital and small letters count as different.
    """,
    input="One line of text. It may be empty and may contain accented letters.",
    output="The repaired line.",
    constraints="0 to 1000 characters.",
    samples=["helllllo\n", "aabbb  c\n"],
    tests=["\n", "a\n", "aa\n", "aaa\n", "aAaAa\n", "ééééé!\n", "abababab\n", "xxxyyyxxx\n", "no    way\n"],
    gen=_stuck, n=11,
    solution="""
    text = input()
    kept = []
    previous = ""
    run = 0
    for ch in text:
        if ch == previous:
            run += 1
        else:
            run = 1
        if run <= 2:
            kept.append(ch)
        previous = ch
    print("".join(kept))
    """,
    oracle="""
    import re
    print(re.sub(r"(.)\\1{2,}", r"\\1\\1", input()))
    """,
    wrong=[("leaves only one of several equal characters", """
    text = input()
    kept = ""
    previous = ""
    for ch in text:
        if ch != previous:
            kept += ch
        previous = ch
    print(kept)
    """), ("does not reset the length of the run", """
    text = input()
    kept = ""
    previous = ""
    run = 1
    for ch in text:
        if ch == previous:
            run += 1
        if run <= 2:
            kept += ch
        previous = ch
    print(kept)
    """), ("allows each character only twice in the whole line", """
    text = input()
    kept = ""
    for ch in text:
        if kept.count(ch) < 2:
            kept += ch
    print(kept)
    """)],
    hints=[
        "What decides whether a character stays? Is it the character itself, or what stands directly before it?",
        "`xxxyyyxxx` becomes `xxyyxx`. The x at the end is allowed again, because something else came in between.",
        "At every character, know how many equal ones stand in a row up to and including this one. It stays if this number is at most 2.",
        "The previous character, the length of the current run, and a list for the characters that stay.",
        "For each character: if it equals the previous one, the run grows by 1, otherwise it starts again at 1. Keep the character if the run is at most 2. Then remember it.",
        "The core is `run = run + 1` or `run = 1`, and then `if run <= 2:`.",
    ],
    proof="After each update, run is the number of equal characters that end at the current one. The first two of every run have the values 1 and 2 and are kept. All later ones have a larger value and are dropped. A different character starts a new run at 1.",
    complexity="O(L) time and space for L characters.",
    failure="Forgetting to set the run back to 1 when the character changes. After the first long run, characters are then lost everywhere.",
    transfer_q="Instead of removing, the program should report the longest run in the line. Which values do you have to keep in addition?",
)

exercise(
    id="B01-E06", slot="guided", title="Below the personal best", family="b01-drop-from-record", skill="running-extreme", level=800, minutes=12,
    statement="""
    A weightlifter writes down one score per training day. On each day the personal best is the highest score up to and including that day. The coach is interested in bad days: by how many points was the score below the personal best of that moment?

    Print the largest such difference. If no score ever fell below the personal best, the answer is 0.
    """,
    input="First line `n`. Second line `n` integers, the scores in the order of the days.",
    output="One integer, the largest difference.",
    constraints="1 ≤ n ≤ 100,000 and −10^9 ≤ score ≤ 10^9",
    samples=["6\n4 9 6 7 12 8\n", "3\n1 2 3\n"],
    tests=["1\n-5\n", "2\n5 -5\n", "2\n-5 5\n", "3\n-3 -8 -2\n", "2\n1000000000 -1000000000\n", "5\n7 7 7 7 7\n", "6\n10 1 20 12 30 25\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n{' '.join(str(rng.randint(-9, 9) + (k if i % 2 else 0)) for k in range(n))}\n")(rng.randint(2, 10) if i < 10 else 600), n=11,
    solution="""
    n = int(input())
    scores = list(map(int, input().split()))
    best = scores[0]
    largest = 0
    for score in scores:
        if score > best:
            best = score
        if best - score > largest:
            largest = best - score
    print(largest)
    """,
    oracle="""
    n = int(input())
    a = list(map(int, input().split()))
    print(max(a[i] - a[j] for j in range(n) for i in range(j + 1)))
    """,
    wrong=[("compares the overall maximum with the overall minimum", """
    n = int(input())
    a = list(map(int, input().split()))
    print(max(a) - min(a))
    """), ("compares only with the day before", """
    n = int(input())
    a = list(map(int, input().split()))
    largest = 0
    for i in range(1, n):
        largest = max(largest, a[i - 1] - a[i])
    print(largest)
    """), ("starts the personal best at 0", """
    n = int(input())
    best = 0
    largest = 0
    for score in map(int, input().split()):
        best = max(best, score)
        largest = max(largest, best - score)
    print(largest)
    """)],
    hints=[
        "For a single day, which two numbers do you need? Which of them can change later, and which cannot?",
        "For 4, 9, 6, 7, 12, 8 the personal bests are 4, 9, 9, 9, 12, 12. The differences are 0, 0, 3, 2, 0, 4.",
        "After each day, `best` is the highest score so far, and `largest` is the largest difference so far.",
        "Two numbers are enough. You need no list of the personal bests, because only the current one matters.",
        "Start with the first score as the best. For each score: raise the best if necessary, then compare best minus score with the largest difference.",
        "The order in the loop is: first `if score > best:`, then `if best - score > largest:`.",
    ],
    proof="After the first update of a turn, best is the highest score up to this day, so best − score is exactly the difference asked for. The second update keeps the largest of these. Every day is handled once, so at the end the maximum over all days has been found.",
    complexity="O(n) time. Besides the input, O(1) memory. The difference can reach 2·10^9 and needs a 64-bit integer in C++ and Rust.",
    failure="Subtracting the overall minimum from the overall maximum. The maximum may come only after the minimum, and then it was not yet the personal best.",
    transfer_q="The coach wants to know on which two days this happened: the day of the personal best and the bad day. When do you store which number?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n = 0;
        long long score = 0;
        if (!(std::cin >> n >> score)) return 1;
        long long best = score, largest = 0;
        for (int i = 1; i < n; ++i) {
            std::cin >> score;
            best = std::max(best, score);
            largest = std::max(largest, best - score);
        }
        std::cout << largest << '\n';
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut scores = text.split_ascii_whitespace().skip(1).map(|w| w.parse::<i64>().expect("integer"));
        let mut best = scores.next().expect("at least one score");
        let mut largest = 0;
        for score in scores {
            best = best.max(score);
            largest = largest.max(best - score);
        }
        println!("{largest}");
    }
    """,
)

exercise(
    id="B01-E07", slot="guided", title="A thick picture frame", family="b01-thick-frame", skill="nested-loops", level=800, minutes=14,
    statement="""
    A picture frame is drawn with characters. The whole drawing has `r` rows and `c` columns. The frame is `w` cells wide on all four sides and is drawn with `#`. The space inside is drawn with `.`.

    If the frame is so wide that nothing is left inside, the whole drawing consists of `#`.
    """,
    input="Three integers `r`, `c` and `w` on one line.",
    output="`r` lines with `c` characters each.",
    constraints="1 ≤ r, c ≤ 60 and 1 ≤ w ≤ 60",
    samples=["5 7 1\n", "6 8 2\n"],
    tests=["1 1 1\n", "1 5 1\n", "3 3 1\n", "4 4 2\n", "5 5 2\n", "2 9 1\n", "3 4 60\n", "9 3 1\n"],
    gen=lambda rng, i: f"{rng.randint(1, 9)} {rng.randint(1, 9)} {rng.randint(1, 3)}\n", n=9,
    solution="""
    rows, cols, w = map(int, input().split())
    for r in range(rows):
        line = ""
        for c in range(cols):
            if r < w or r >= rows - w or c < w or c >= cols - w:
                line += "#"
            else:
                line += "."
        print(line)
    """,
    oracle="""
    rows, cols, w = map(int, input().split())
    full = "#" * cols
    middle = "#" * w + "." * (cols - 2 * w) + "#" * w if cols > 2 * w else full
    inner = max(0, rows - 2 * w)
    picture = [full] * w + [middle] * inner + [full] * w if inner else [full] * rows
    print("\\n".join(picture))
    """,
    wrong=[("the lower and right edges are one cell too thin", """
    rows, cols, w = map(int, input().split())
    for r in range(rows):
        line = ""
        for c in range(cols):
            if r < w or r > rows - w or c < w or c > cols - w:
                line += "#"
            else:
                line += "."
        print(line)
    """), ("draws only the four corners", """
    rows, cols, w = map(int, input().split())
    for r in range(rows):
        line = ""
        for c in range(cols):
            if (r < w or r >= rows - w) and (c < w or c >= cols - w):
                line += "#"
            else:
                line += "."
        print(line)
    """), ("ignores the width of the frame", """
    rows, cols, w = map(int, input().split())
    for r in range(rows):
        line = ""
        for c in range(cols):
            if r == 0 or r == rows - 1 or c == 0 or c == cols - 1:
                line += "#"
            else:
                line += "."
        print(line)
    """)],
    hints=[
        "Choose a single cell. How do you decide from its row and column whether it belongs to the frame?",
        "With 5 rows and w = 1, the rows 0 and 4 are completely filled. With 6 rows and w = 2, they are 0, 1, 4 and 5.",
        "A cell belongs to the frame if it is close enough to at least one edge. There are four edges, so there are four conditions.",
        "Two loops: one for the rows, one for the columns. For each row, one text that is built up.",
        "For each row, start an empty line. For each column, check the four edges and attach `#` or `.`. Then print the line.",
        "Top edge: `r < w`. Bottom edge: `r >= rows - w`. The columns follow the same pattern.",
    ],
    proof="The first w rows have the numbers 0 to w − 1, the last w rows the numbers rows − w to rows − 1, and the same holds for columns. The condition is true exactly when a cell lies in one of these four strips, which is the definition of the frame. Each cell is visited once and in reading order.",
    complexity="O(r · c) time and O(c) memory for the current line.",
    failure="Using `>` instead of `>=` at the lower and right edges. The frame then looks right at the top left and is too thin at the bottom right.",
    transfer_q="The frame should get a second, thinner frame inside, separated by one empty cell. Can you express everything through the distance to the nearest edge?",
)


def _limits(rng, i):
    lo = rng.randint(-5, 5)
    hi = lo + rng.randint(0, 15)
    k = rng.randint(0, 4)
    return f"{lo} {hi} {k}\n{' '.join(str(rng.randint(lo - 2, hi + 3)) for _ in range(k))}\n" if k else f"{lo} {hi} 0\n\n"


exercise(
    id="B01-E08", slot="guided", title="A test list for the ticket machine", family="b01-boundary-list", skill="test-design", level=800, minutes=14,
    statement="""
    A ticket machine accepts whole numbers from `lo` to `hi`. Its answer can change at certain limits. If `t` is a limit, then `t` is the first value of a new group, and `t − 1` is the last value of the old one.

    Print the test values that belong on a short list: `lo`, `hi`, and for each limit `t` the values `t − 1` and `t`. Leave out values that the machine does not accept. Print each value only once, in increasing order.
    """,
    input="First line: `lo`, `hi` and `k`, the number of limits. Second line: `k` integers, the limits in any order. For `k = 0` the second line is empty or missing.",
    output="The test values on one line, separated by spaces.",
    constraints="−10^9 ≤ lo ≤ hi ≤ 10^9 and 0 ≤ k ≤ 1000. The limits lie between −10^9 and 10^9. They may lie outside the accepted range and may appear more than once.",
    samples=["0 120 2\n18 6\n", "1 10 3\n2 11 40\n"],
    tests=["5 5 0\n", "5 5 1\n5\n", "5 5 1\n6\n", "0 10 2\n4 5\n", "0 10 2\n0 11\n", "-3 3 1\n0\n", "0 10 3\n7 7 7\n", "-1000000000 1000000000 1\n-1000000000\n"],
    gen=_limits, n=11,
    solution="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    lo, hi, k = data[:3]
    candidates = [lo, hi]
    for t in data[3:3 + k]:
        candidates.append(t - 1)
        candidates.append(t)
    chosen = set()
    for value in candidates:
        if lo <= value <= hi:
            chosen.add(value)
    print(*sorted(chosen))
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    lo, hi = data[0], data[1]
    limits = sorted(data[3:])
    out = [lo]
    for t in limits:
        for value in (t - 1, t):
            if out[-1] < value <= hi:
                out.append(value)
    if out[-1] < hi:
        out.append(hi)
    print(" ".join(map(str, out)))
    """,
    wrong=[("tests t and t + 1 instead of t - 1 and t", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    lo, hi, k = data[:3]
    values = {lo, hi}
    for t in data[3:]:
        values |= {t, t + 1}
    print(*sorted(v for v in values if lo <= v <= hi))
    """), ("keeps values the machine does not accept", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    lo, hi, k = data[:3]
    values = {lo, hi}
    for t in data[3:]:
        values |= {t - 1, t}
    print(*sorted(values))
    """), ("checks t but never checks t - 1", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    lo, hi, k = data[:3]
    values = {lo, hi}
    for t in data[3:]:
        if lo <= t <= hi:
            values |= {t - 1, t}
    print(*sorted(values))
    """), ("prints values more than once", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    lo, hi, k = data[:3]
    values = [lo, hi]
    for t in data[3:]:
        values += [t - 1, t]
    print(*sorted(v for v in values if lo <= v <= hi))
    """)],
    hints=[
        "First write the list for one limit by hand: 0 to 120 with a change at 18. Which four values are they?",
        "For 0 to 120 with the limits 6 and 18 you get 0, 5, 6, 17, 18, 120. Now make a limit equal to lo and see what happens.",
        "A value belongs on the list if it has a reason (end or limit) and is accepted. Both checks are made for each value on its own.",
        "Collect all candidates first. A *set* keeps each value only once, and `sorted` puts them in order.",
        "Collect lo, hi and for each limit t − 1 and t. Throw out everything outside lo to hi. Remove repeated values. Sort. Print.",
        "`lo <= value <= hi` is the check, and `print(*sorted(chosen))` prints the result on one line.",
    ],
    proof="Every value required by the statement becomes a candidate, and nothing else does. The check removes exactly the values that are not accepted. The set removes repeated values, and sorting gives the required order. Since lo ≤ hi, both ends are always on the list.",
    complexity="O(k log k) time because of the sorting, and O(k) memory.",
    failure="Checking only whether t is accepted and then adding both values. For t = lo the value t − 1 lies just outside the range.",
    transfer_q="The machine now accepts amounts in steps of 5 cents. What is the last value before a limit then?",
)

exercise(
    id="B01-E11", slot="debug", title="Everything is a vowel", family="b01-always-true-condition", skill="boolean-logic", level=700, minutes=10,
    statement="""
    The program in the editor should count how many characters of a line are one of the vowels a, e, i, o or u, written as small or capital letters. A pupil tested it with `a` and with `aeiou` and got the right answers. For `sky` it says 3.

    Find the condition that does not mean what it seems to say, and repair the program.
    """,
    input="One line of text without accented letters. It may be empty.",
    output="The number of vowels.",
    constraints="0 to 1000 characters.",
    samples=["sky\n", "Open the door\n"],
    tests=["\n", "aeiou\n", "AEIOU\n", "xyz\n", "aA bB\n", "12 34!\n", "Queue\n"],
    gen=lambda rng, i: "".join(rng.choice("aeiouAEIOUbcdxyzTRW ") for _ in range(rng.randint(1, 16))).strip() + "\n", n=9,
    starter="""
    text = input()
    vowels = 0
    for ch in text:
        if ch == "a" or "e" or "i" or "o" or "u":
            vowels += 1
    print(vowels)
    """,
    solution="""
    text = input()
    vowels = 0
    for ch in text:
        if ch in "aeiouAEIOU":
            vowels += 1
    print(vowels)
    """,
    oracle="""
    text = input().lower()
    print(sum(text.count(v) for v in ("a", "e", "i", "o", "u")))
    """,
    wrong=[("repairs the condition but forgets capital letters", """
    text = input()
    vowels = 0
    for ch in text:
        if ch == "a" or ch == "e" or ch == "i" or ch == "o" or ch == "u":
            vowels += 1
    print(vowels)
    """), ("replaces or by and", """
    text = input()
    vowels = 0
    for ch in text:
        if ch == "a" and ch == "e" and ch == "i" and ch == "o" and ch == "u":
            vowels += 1
    print(vowels)
    """)],
    hints=[
        "For which characters does the count go up? Try a line without any vowel.",
        "For `x` the answer should be 0. The first question, `ch == \"a\"`, is answered no. What does Python look at next?",
        "`or` stands between complete conditions. `\"e\"` on its own is not a question about ch, and every text that is not empty counts as true.",
        "You need either a complete comparison for each vowel or one question of the kind \"is ch contained in this text?\".",
        "Keep the loop and the counter. Replace only the condition, and think of the capital letters too.",
        "`ch in \"aeiou\"` asks whether the character appears in the text. Five letters are still missing.",
    ],
    proof="For a single character, `ch in \"aeiouAEIOU\"` is true exactly if it is one of these ten letters. The loop visits every character once and adds 1 exactly in these cases, so the result is the number of vowels.",
    complexity="O(L) time for L characters, since each check looks at no more than ten letters. O(1) extra memory.",
    failure="Testing only with vowels. For those, a condition that is always true gives the right answers.",
    transfer_q="A line may now contain accented letters such as é, and é should count as a vowel. What do you have to decide before you write the condition?",
)


def _numbers(rng, i):
    n = rng.randint(1, 7)
    return f"{n}\n{' '.join(str(rng.randint(1, 9 if i % 2 else 30)) for _ in range(n))}\n"


exercise(
    id="B01-E12", slot="contrast", title="Are all the raffle numbers different?", family="b01-all-different", skill="nested-loops", level=800, minutes=12,
    statement="""
    A raffle is fair only if no number was printed twice. The flawed program goes through the tickets in the given order and reports `repeated` if a number is equal to the one before it. Otherwise it reports `all different`.

    Its author tried `1 2 3` and `5 5 8`, and both answers were right. Do not repair it yet. First give one legal input for which the program is wrong. Then write a correct version.
    """,
    input="First line `n`. Second line `n` integers in any order.",
    output="`repeated` or `all different`.",
    constraints="1 ≤ n ≤ 1000 and 1 ≤ number ≤ 10^6",
    samples=["3\n5 5 8\n", "3\n1 2 3\n"],
    tests=["1\n4\n", "3\n1 2 1\n", "2\n7 7\n", "2\n7 8\n", "6\n1 2 3 4 5 1\n", "5\n9 3 4 3 1\n", "4\n10 1 11 110\n"],
    gen=_numbers, n=11,
    flawed="""
    n = int(input())
    a = list(map(int, input().split()))
    answer = "all different"
    for i in range(1, n):
        if a[i] == a[i - 1]:
            answer = "repeated"
    print(answer)
    """,
    valid="""
    try:
        n = int(input())
        a = list(map(int, input().split()))
        ok = 1 <= n <= 1000 and len(a) == n and all(1 <= x <= 10**6 for x in a)
    except (ValueError, EOFError):
        ok = False
    print("valid" if ok else "invalid: give n, then n numbers from 1 to 1000000")
    """,
    solution="""
    n = int(input())
    a = list(map(int, input().split()))
    answer = "all different"
    for i in range(n):
        for j in range(i + 1, n):
            if a[i] == a[j]:
                answer = "repeated"
    print(answer)
    """,
    oracle="""
    n = int(input())
    a = input().split()
    print("all different" if len(set(a)) == n else "repeated")
    """,
    wrong=[("compares only neighbours", """
    n = int(input())
    a = list(map(int, input().split()))
    answer = "all different"
    for i in range(1, n):
        if a[i] == a[i - 1]:
            answer = "repeated"
    print(answer)
    """), ("compares every ticket with itself as well", """
    n = int(input())
    a = list(map(int, input().split()))
    answer = "all different"
    for i in range(n):
        for j in range(n):
            if a[i] == a[j]:
                answer = "repeated"
    print(answer)
    """), ("compares only with the first ticket", """
    n = int(input())
    a = list(map(int, input().split()))
    answer = "all different"
    for i in range(1, n):
        if a[i] == a[0]:
            answer = "repeated"
    print(answer)
    """)],
    hints=[
        "Which pairs of tickets does the flawed program compare, and which does it never compare?",
        "You need two equal numbers that the program does not see as neighbours. Three tickets are enough.",
        "\"All different\" is a statement about *all* pairs. A single equal pair disproves it.",
        "The list and two positions are enough. One position picks a ticket, the other goes through the later ones.",
        "For every i, and for every j after i: if the two numbers are equal, remember `repeated`. Print the answer at the end.",
        "The inner loop is `for j in range(i + 1, n):`. If it starts at 0, every ticket is also compared with itself.",
    ],
    proof="Every pair of different positions i < j is compared exactly once. If two tickets are equal, their pair is among them and the answer becomes repeated. If the answer never changes, no pair is equal, so all numbers are different.",
    complexity="O(n²) comparisons, about 500,000 for n = 1000, and O(1) extra memory. With a set it would be O(n) on average.",
    failure="Checking only neighbours. That would be enough in a sorted list, but nobody promised that the input is sorted.",
    transfer_q="Suppose the numbers are guaranteed to be sorted. Which of the two programs would you use then, and why?",
)

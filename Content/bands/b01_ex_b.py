from authoring import exercise

exercise(
    id="B01-E13", slot="checkpoint", title="Digits for the house numbers", family="b01-digit-supply", skill="accumulate-until", level=750, minutes=15,
    statement="""
    A workshop makes house numbers from single metal digits. It starts with house 1, then makes house 2, house 3 and so on. House 7 needs one digit, house 12 needs two, house 105 needs three. The kind of digit does not matter, only how many are used.

    There are `d` digits in stock. A house number is only begun if there are enough digits for the whole number. At the first house for which this is not the case, the work stops.

    Print how many house numbers are finished and how many digits are left over.
    """,
    input="One integer `d`.", output="Two integers separated by a space: finished house numbers and leftover digits.",
    constraints="0 ≤ d ≤ 1,000,000",
    samples=["12\n", "9\n"], tests=["0\n", "1\n", "10\n", "11\n", "189\n", "190\n", "191\n", "192\n", "1000000\n"],
    gen=lambda rng, i: f"{rng.randint(0, 10 ** (i % 5 + 1))}\n", n=9,
    solution="""
    d = int(input())
    house = 0
    left = d
    while left >= len(str(house + 1)):
        house += 1
        left -= len(str(house))
    print(house, left)
    """,
    oracle="""
    d = int(input())
    done, width, group = 0, 1, 9
    while d >= width * group:
        d -= width * group
        done += group
        width += 1
        group *= 10
    print(done + d // width, d % width)
    """,
    wrong=[("starts a number for which the digits do not last", """
    d = int(input())
    house = 0
    left = d
    while left > 0:
        house += 1
        left -= len(str(house))
    print(house, left)
    """), ("stops when the digits would run out exactly", """
    d = int(input())
    house = 0
    left = d
    while left > len(str(house + 1)):
        house += 1
        left -= len(str(house))
    print(house, left)
    """), ("looks at the length of the finished number instead of the next one", """
    d = int(input())
    house = 0
    left = d
    while left >= len(str(house)):
        house += 1
        left -= len(str(house))
    print(house, left)
    """)],
    hints=[
        "What must be checked *before* the workshop begins the next number?",
        "With 12 digits, the houses 1 to 9 use nine. House 10 needs two more, so one is left. House 11 is no longer possible.",
        "At every check, the digits used for houses 1 to `house` plus the digits left over equal d.",
        "Two numbers: the last finished house and the digits that remain. The length of a number is the length of its text.",
        "As long as there are enough digits for the next house: go to the next house and subtract its digits. Then print both numbers.",
        "The number of digits of the next house is `len(str(house + 1))`.",
    ],
    proof="A turn happens only if the next house number can be made completely, so left never becomes negative. The loop stops at the first house that is not possible, exactly as described. Used and leftover digits always add up to d, so both printed values are right.",
    complexity="O(h) turns for h finished houses, about 202,000 for the largest d. Counting whole groups of equal length needs only O(log d) steps.",
    failure="Asking whether *any* digits are left. The last number is then begun although it cannot be finished, and the rest becomes negative.",
    transfer_q="The workshop begins at house 95 instead of house 1. Which start values change, and which condition stays the same?",
)


def _date(rng, i):
    y = rng.choice([1600, 1700, 1900, 2000, 2023, 2024, 2100, 4, 100, 400, 9999])
    return f"{rng.choice([1, 28, 29, 29, 30, 31])} {rng.choice([1, 2, 2, 2, 4, 6, 9, 11, 12])} {y}\n"


exercise(
    id="B01-E14", slot="checkpoint", title="Does this day exist?", family="b01-real-date", skill="boolean-logic", level=800, minutes=15,
    statement="""
    A form asks for a date as three whole numbers: day, month and year. People type all kinds of things, for example 31 4 2023. Decide whether the day exists.

    January, March, May, July, August, October and December have 31 days. April, June, September and November have 30. February has 28 days, and 29 in a leap year. A year is a leap year if it is divisible by 4. Years divisible by 100 are an exception and are not leap years, unless they are also divisible by 400.
    """,
    input="Three integers `day`, `month` and `year` on one line.",
    output="`real` if the day exists, otherwise `invented`.",
    constraints="0 ≤ day ≤ 99, 0 ≤ month ≤ 99, 1 ≤ year ≤ 9999",
    samples=["31 4 2023\n", "29 2 2024\n"],
    tests=["29 2 1900\n", "29 2 2000\n", "29 2 2023\n", "28 2 1900\n", "0 5 2020\n", "1 0 2020\n", "1 13 2020\n", "31 12 9999\n", "32 1 2020\n", "30 2 2024\n", "31 8 2021\n", "30 11 2021\n"],
    gen=_date, n=12,
    solution="""
    day, month, year = map(int, input().split())
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    if month in (4, 6, 9, 11):
        longest = 30
    elif month == 2:
        longest = 29 if leap else 28
    else:
        longest = 31
    if 1 <= month <= 12 and 1 <= day <= longest:
        print("real")
    else:
        print("invented")
    """,
    oracle="""
    from datetime import date
    day, month, year = map(int, input().split())
    try:
        date(year, month, day)
        print("real")
    except ValueError:
        print("invented")
    """,
    wrong=[("treats every year divisible by 4 as a leap year", """
    day, month, year = map(int, input().split())
    lengths = [31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    print("real" if 1 <= month <= 12 and 1 <= day <= lengths[month - 1] else "invented")
    """), ("forgets the exception for 400", """
    day, month, year = map(int, input().split())
    leap = year % 4 == 0 and year % 100 != 0
    lengths = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    print("real" if 1 <= month <= 12 and 1 <= day <= lengths[month - 1] else "invented")
    """), ("does not check the month and the lower end", """
    day, month, year = map(int, input().split())
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    longest = 31
    if month in (4, 6, 9, 11):
        longest = 30
    if month == 2:
        longest = 29 if leap else 28
    print("real" if day <= longest else "invented")
    """)],
    hints=[
        "Three things can be wrong: the month, the day, or both together. In which order do you check them?",
        "Compare 29 2 1900, 29 2 2000, 29 2 2023 and 29 2 2024. Only two of these days exist.",
        "A day exists exactly if the month lies between 1 and 12 and the day between 1 and the length of this month.",
        "One number is the bridge: the length of the month. One yes-or-no value tells you whether it is a leap year.",
        "Work out leap. Work out the length of the month, with 30, 28 or 29, and 31 for all others. Then check month and day with one condition.",
        "`year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)` states the rule for leap years. Mind the brackets.",
    ],
    proof="The leap condition follows the sentence word for word: divisible by 4, and not divisible by 100 unless also by 400. The length then fits for each of the twelve months. The final condition requires a legal month and a day from 1 to this length, which is the definition of an existing day.",
    complexity="O(1) time and space.",
    failure="Forgetting the lower end. Day 0 and month 0 are typed too, and neither exists.",
    transfer_q="Print the date of the following day instead. How many different cases are there, and which of them did you already solve here?",
)

exercise(
    id="B01-E15", slot="checkpoint", title="Two dripping taps", family="b01-exactly-one-drip", skill="integer-division", level=750, minutes=12,
    statement="""
    Two taps drip in a quiet kitchen. The first one drips in the seconds a, 2a, 3a and so on, the second one in the seconds b, 2b, 3b and so on. If both drip in the same second, you hear only one sound, and it annoys nobody. A second with exactly one drip is annoying.

    How many of the seconds 1 to n are annoying?
    """,
    input="Three integers `n`, `a` and `b` on one line.",
    output="One integer, the number of annoying seconds.",
    constraints="1 ≤ n ≤ 200,000 and 1 ≤ a, b ≤ 200,000",
    samples=["12 2 3\n"], tests=["1 1 1\n", "10 1 2\n", "10 4 4\n", "10 11 12\n", "10 10 11\n", "24 4 6\n", "200000 1 200000\n", "200000 6 15\n"],
    gen=lambda rng, i: f"{rng.randint(1, 60)} {rng.randint(1, 9)} {rng.randint(1, 9)}\n", n=9,
    solution="""
    n, a, b = map(int, input().split())
    annoying = 0
    for second in range(1, n + 1):
        first = second % a == 0
        other = second % b == 0
        if first != other:
            annoying += 1
    print(annoying)
    """,
    oracle="""
    from math import lcm
    n, a, b = map(int, input().split())
    print(n // a + n // b - 2 * (n // lcm(a, b)))
    """,
    wrong=[("also counts seconds in which both drip", """
    n, a, b = map(int, input().split())
    annoying = 0
    for second in range(1, n + 1):
        if second % a == 0 or second % b == 0:
            annoying += 1
    print(annoying)
    """), ("does not look at the last second", """
    n, a, b = map(int, input().split())
    annoying = 0
    for second in range(1, n):
        if (second % a == 0) != (second % b == 0):
            annoying += 1
    print(annoying)
    """), ("assumes both drip together only every a times b seconds", """
    n, a, b = map(int, input().split())
    print(n // a + n // b - 2 * (n // (a * b)))
    """)],
    hints=[
        "What must be true about a single second so that it counts? Say it without the word \"or\".",
        "For n = 12, a = 2, b = 3: the seconds 2, 3, 4, 8, 9 and 10 count. The seconds 6 and 12 do not.",
        "The first tap drips in second s exactly if dividing s by a leaves nothing over.",
        "One number for the count is enough. For each second there are two yes-or-no questions.",
        "For each second from 1 to n: answer both questions. If the answers are different, count the second.",
        "Two yes-or-no values can be compared directly: `first != other`.",
    ],
    proof="A second counts exactly if one of the two questions is answered yes and the other no, so if the two answers differ. The loop looks at every second from 1 to n once and asks precisely this. So the count is right.",
    complexity="O(n) time and O(1) memory. With counting by formula it would be O(log) for the common multiple.",
    failure="Using `or`. This also counts the seconds in which both taps drip.",
    transfer_q="A third tap is added, and a second is annoying if exactly one of the three drips. Does your comparison still work?",
)

exercise(
    id="B01-E16", slot="checkpoint", title="The silver medal", family="b01-second-distinct", skill="running-extreme", level=800, minutes=14,
    statement="""
    At a school sports day everyone with the highest number of points gets a gold medal, no matter how many they are. The silver medal goes to the next lower number of points that anybody reached.

    Print the number of points needed for silver. If everyone has the same number of points, nobody gets silver. Then print `no silver`.
    """,
    input="First line `n`. Second line `n` integers, the points in any order. Points can be negative because of penalties.",
    output="One integer or `no silver`.",
    constraints="1 ≤ n ≤ 100,000 and −10^9 ≤ points ≤ 10^9",
    samples=["5\n8 12 12 5 8\n", "3\n4 4 4\n"],
    tests=["1\n0\n", "2\n1 2\n", "2\n2 1\n", "3\n-5 -1 -1\n", "4\n9 9 9 -7\n", "4\n0 0 -1 -2\n", "5\n1 2 3 4 5\n", "5\n5 4 3 2 1\n", "3\n-1000000000 1000000000 -1000000000\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n{' '.join(str(rng.randint(-3, 3)) for _ in range(n))}\n")(rng.randint(1, 7)), n=11,
    solution="""
    n = int(input())
    points = list(map(int, input().split()))
    gold = points[0]
    silver = None
    for p in points:
        if p > gold:
            silver = gold
            gold = p
        elif p < gold and (silver is None or p > silver):
            silver = p
    print("no silver" if silver is None else silver)
    """,
    oracle="""
    n = int(input())
    values = sorted(set(map(int, input().split())))
    print(values[-2] if len(values) > 1 else "no silver")
    """,
    wrong=[("takes the second place in the sorted list, even if it is equal", """
    n = int(input())
    a = sorted(map(int, input().split()))
    print(a[-2] if n > 1 else "no silver")
    """), ("forgets that the old gold becomes silver", """
    n = int(input())
    a = list(map(int, input().split()))
    gold = a[0]
    silver = None
    for p in a:
        if p > gold:
            gold = p
        elif p < gold and (silver is None or p > silver):
            silver = p
    print("no silver" if silver is None else silver)
    """), ("uses 0 to mean that there is no silver yet", """
    n = int(input())
    a = list(map(int, input().split()))
    gold = max(a)
    silver = 0
    for p in a:
        if p < gold and p > silver:
            silver = p
    print("no silver" if silver == 0 else silver)
    """)],
    hints=[
        "How many different numbers of points does it take for there to be a silver medal at all?",
        "For 8, 12, 12, 5, 8 silver is 8, not 12. For 4, 4, 4 there is none.",
        "After each number, gold is the highest value so far, and silver is the highest value below gold so far, if there is one.",
        "Two values are enough. For \"does not exist yet\" you need a sign that cannot be confused with a number of points.",
        "If the new number is above gold: the old gold becomes silver, the new number becomes gold. Otherwise, if it is below gold and better than silver so far: it becomes silver.",
        "`None` is a good sign for \"not there yet\", and you check it with `silver is None`.",
    ],
    proof="A value above gold makes the old gold the highest value below it, because everything seen before was at most the old gold. A value equal to gold changes nothing. A value between silver and gold replaces silver. So after every step both values fit their description, and at the end they hold for everyone.",
    complexity="O(n) time and O(1) memory besides the list. Sorting would need O(n log n).",
    failure="Taking the second element of the sorted list. If several people have the highest number, that is gold once more.",
    transfer_q="Now bronze is awarded too. How many comparisons do you need per number, and at which point would you rather sort?",
)


def _peaks(rng, i):
    r, c = rng.randint(1, 5), rng.randint(1, 5)
    hi = [2, 4, 9][i % 3]
    return f"{r} {c}\n" + "".join(" ".join(str(rng.randint(0, hi)) for _ in range(c)) + "\n" for _ in range(r))


exercise(
    id="B01-E17", slot="checkpoint", title="Lookout points", family="b01-lookouts", skill="nested-loops", level=800, minutes=16,
    statement="""
    A map shows the height of the land in small squares. A square is a lookout point if it is higher than every square that shares a side with it. Squares that touch only at a corner do not matter. A square at the edge of the map has fewer neighbours, and only those that exist count.

    How many lookout points does the map have?
    """,
    input="First line: `r` and `c`. Then `r` lines with `c` integers each, the heights.",
    output="One integer.",
    constraints="1 ≤ r, c ≤ 100 and 0 ≤ height ≤ 9000",
    samples=["3 4\n1 5 2 2\n3 4 1 6\n9 2 3 1\n"],
    tests=["1 1\n0\n", "1 4\n3 3 1 2\n", "4 1\n1\n2\n2\n5\n", "2 2\n1 2\n2 1\n", "2 2\n5 5\n5 5\n", "3 3\n1 1 1\n1 2 1\n1 1 1\n", "3 3\n9 1 9\n1 9 1\n9 1 9\n", "2 3\n1 2 7\n8 3 2\n"],
    gen=_peaks, n=11,
    solution="""
    r, c = map(int, input().split())
    land = []
    for _ in range(r):
        land.append(list(map(int, input().split())))
    lookouts = 0
    for i in range(r):
        for j in range(c):
            high = land[i][j]
            free = True
            if i > 0 and land[i - 1][j] >= high:
                free = False
            if i + 1 < r and land[i + 1][j] >= high:
                free = False
            if j > 0 and land[i][j - 1] >= high:
                free = False
            if j + 1 < c and land[i][j + 1] >= high:
                free = False
            if free:
                lookouts += 1
    print(lookouts)
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    r, c, h = data[0], data[1], data[2:]
    beaten = set()
    for p in range(r * c):
        for q in ([p + 1] if (p + 1) % c else []) + ([p + c] if p + c < r * c else []):
            if h[p] <= h[q]:
                beaten.add(p)
            if h[q] <= h[p]:
                beaten.add(q)
    print(r * c - len(beaten))
    """,
    wrong=[("reads beyond the edge on the left and at the top", """
    r, c = map(int, input().split())
    land = [list(map(int, input().split())) for _ in range(r)]
    total = 0
    for i in range(r):
        for j in range(c):
            ok = True
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if i + a < r and j + b < c and land[i + a][j + b] >= land[i][j]:
                    ok = False
            total += ok
    print(total)
    """), ("accepts neighbours of the same height", """
    r, c = map(int, input().split())
    land = [list(map(int, input().split())) for _ in range(r)]
    total = 0
    for i in range(r):
        for j in range(c):
            ok = True
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if 0 <= i + a < r and 0 <= j + b < c and land[i + a][j + b] > land[i][j]:
                    ok = False
            total += ok
    print(total)
    """), ("leaves out the squares at the edge", """
    r, c = map(int, input().split())
    land = [list(map(int, input().split())) for _ in range(r)]
    total = 0
    for i in range(1, r - 1):
        for j in range(1, c - 1):
            h = land[i][j]
            total += h > land[i - 1][j] and h > land[i + 1][j] and h > land[i][j - 1] and h > land[i][j + 1]
    print(total)
    """)],
    hints=[
        "Choose one square in the middle and one in a corner. How many neighbours do you check for each of them?",
        "In the example map, the 5 at the top is a lookout point: its neighbours are 1, 2 and 4. Three more squares count. Find them.",
        "A square counts if *none* of its existing neighbours is equally high or higher. A single one is enough to rule it out.",
        "A list of rows. `land[i][j]` is the height in row i and column j. You also need a yes-or-no value for each square.",
        "For each square: assume that it is a lookout point. Check up, down, left and right, but only where there is a neighbour. If one is not lower, the assumption is wrong. Count at the end.",
        "For the neighbour above: `if i > 0 and land[i - 1][j] >= high:`. The first part protects the second.",
    ],
    proof="Every square is visited once. Its value free starts as True and becomes False exactly if an existing neighbour is not lower. So it stays True exactly for the squares that are higher than all their neighbours, and these are counted.",
    complexity="O(r · c) time, with at most four comparisons per square, and O(r · c) memory for the map.",
    failure="Forgetting the check for the upper and left edges. Python then takes the opposite side of the map with position −1 and reports no error.",
    transfer_q="Now the squares that touch at a corner count as neighbours too. How do you avoid writing eight almost identical conditions?",
)

exercise(
    id="B01-E18", slot="checkpoint", title="The turned letter wheel", family="b01-letter-wheel", skill="string-walk", level=800, minutes=14,
    statement="""
    Two friends write secret notes with a wheel on which the letters a to z stand in a circle, so that a follows z again. To write a letter, they turn the wheel by `k` places and take the letter found there. With `k = 2`, a becomes c and y becomes a. If `k` is negative, they turn it in the other direction.

    Capital letters are treated in the same way and stay capital letters. All other characters are left as they are.
    """,
    input="First line: the integer `k`. Second line: the text, with characters from the usual English keyboard only.",
    output="The changed text.",
    constraints="−1000 ≤ k ≤ 1000. The text has 1 to 1000 characters and begins and ends with a character other than a space.",
    samples=["2\nHey, Zoe!\n", "-1\nabc 123\n"],
    tests=["0\nNothing changes.\n", "26\nFull circle\n", "-27\nAaZz\n", "1000\nxyz XYZ\n", "13\n[@`{ aAzZ\n", "-1000\nq\n", "25\nb B\n"],
    gen=lambda rng, i: f"{rng.randint(-60, 60)}\n" + "".join(rng.choice("abcxyzABCXYZmM ,.!7") for _ in range(rng.randint(1, 14))).strip(" ") + "x\n", n=9,
    solution="""
    k = int(input())
    text = input()
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            place = ord(ch) - ord("a")
            out.append(chr((place + k) % 26 + ord("a")))
        elif "A" <= ch <= "Z":
            place = ord(ch) - ord("A")
            out.append(chr((place + k) % 26 + ord("A")))
        else:
            out.append(ch)
    print("".join(out))
    """,
    oracle="""
    from string import ascii_lowercase as low, ascii_uppercase as up
    k = int(input())
    text = input()
    wheel = {}
    for letters in (low, up):
        turned = list(letters)
        for _ in range(abs(k)):
            if k > 0:
                turned.append(turned.pop(0))
            else:
                turned.insert(0, turned.pop())
        wheel.update(zip(letters, turned))
    print("".join(wheel.get(ch, ch) for ch in text))
    """,
    wrong=[("does not close the circle", """
    k = int(input())
    text = input()
    out = ""
    for ch in text:
        if "a" <= ch <= "z" or "A" <= ch <= "Z":
            out += chr(max(32, ord(ch) + k))
        else:
            out += ch
    print(out)
    """), ("closes the circle only once", """
    k = int(input())
    out = ""
    for ch in input():
        if ch.isalpha():
            base = 97 if ch.islower() else 65
            p = ord(ch) - base + k
            if p > 25:
                p -= 26
            if p < 0:
                p += 26
            out += chr(max(32, base + p))
        else:
            out += ch
    print(out)
    """), ("changes capital letters into small ones", """
    k = int(input())
    out = ""
    for ch in input().lower():
        if "a" <= ch <= "z":
            out += chr((ord(ch) - 97 + k) % 26 + 97)
        else:
            out += ch
    print(out)
    """)],
    hints=[
        "What happens to a letter, to a space, and to a capital letter? These are three different cases.",
        "With k = 2, z becomes b. With k = −1, a becomes z. With k = 27, a becomes b.",
        "Give a to z the places 0 to 25. After turning, the new place must again lie between 0 and 25, however large k is.",
        "Build the result in a list of characters. For the places, `ord` and `chr` are enough.",
        "For each character: if it is a letter, work out its place, add k, bring it back into the circle, turn it into a letter. Otherwise keep it.",
        "`(place + k) % 26` is never negative in Python. Then add `ord(\"a\")` or `ord(\"A\")` again.",
    ],
    proof="The places 0 to 25 form a circle of 26 places. Adding k and taking the remainder modulo 26 gives the place that lies k steps further on, for negative k too, because Python's remainder is never negative here. The start of the right alphabet is added again, so the case is kept. All other characters are copied.",
    complexity="O(L) time and space for L characters, independent of the size of k.",
    failure="Adding 26 or subtracting it only once. For k = 1000 this is not enough. In C++ and Rust the remainder of a negative number also has to be corrected.",
    transfer_q="You have a note but not k. You know that the word \"the\" appears in it. How many attempts do you need at most?",
)

exercise(
    id="B01-E19", slot="transfer", title="The leaking rain barrel", family="b01-leaky-barrel", skill="accumulate-until", level=800, minutes=16,
    statement="""
    A rain barrel is empty at first. During each day some rain falls into it. In the evening the gardener looks at the level. If it is at least `g` litres, there is enough to water the garden. During the night `s` litres leak out, or everything if less than `s` litres are in the barrel.

    On which day can the garden be watered for the first time? Days are numbered from 1. If it never happens in the recorded days, print `never`.
    """,
    input="First line: `n`, `g` and `s`. Second line: `n` integers, the litres of rain on each day.",
    output="The number of the day, or `never`.",
    constraints="1 ≤ n ≤ 100,000, 1 ≤ g ≤ 10^9, 0 ≤ s ≤ 10^9 and 0 ≤ rain ≤ 10^9",
    samples=["5 10 2\n4 0 7 5 1\n", "3 10 5\n6 6 6\n"],
    tests=["1 5 0\n5\n", "1 5 0\n4\n", "3 6 0\n2 2 2\n", "4 5 3\n0 0 4 4\n", "3 4 9\n3 3 4\n", "5 9 3\n5 5 5 5 5\n", "3 1 1\n0 0 0\n", "2 1000000000 1000000000\n999999999 1000000000\n"],
    gen=lambda rng, i: (lambda n: f"{n} {rng.randint(3, 14)} {rng.randint(0, 4)}\n{' '.join(str(rng.randint(0, 6)) for _ in range(n))}\n")(rng.randint(2, 10)), n=11,
    solution="""
    n, g, s = map(int, input().split())
    rain = list(map(int, input().split()))
    level = 0
    answer = "never"
    for day in range(n):
        level += rain[day]
        if level >= g:
            answer = day + 1
            break
        level = max(0, level - s)
    print(answer)
    """,
    oracle="""
    n, g, s = map(int, input().split())
    a = list(map(int, input().split()))
    answer = "never"
    for j in reversed(range(n)):
        # The level on day j is the best "started empty on day i" account.
        if max(sum(a[i:j + 1]) - s * (j - i) for i in range(j + 1)) >= g:
            answer = j + 1
    print(answer)
    """,
    wrong=[("lets the level fall below zero", """
    n, g, s = map(int, input().split())
    level = 0
    answer = "never"
    for day, r in enumerate(map(int, input().split()), 1):
        level += r
        if level >= g:
            answer = day
            break
        level -= s
    print(answer)
    """), ("looks at the level only after the leak", """
    n, g, s = map(int, input().split())
    level = 0
    answer = "never"
    for day, r in enumerate(map(int, input().split()), 1):
        level = max(0, level + r - s)
        if level >= g:
            answer = day
            break
    print(answer)
    """), ("ignores the leak", """
    n, g, s = map(int, input().split())
    level = 0
    answer = "never"
    for day, r in enumerate(map(int, input().split()), 1):
        level += r
        if level >= g:
            answer = day
            break
    print(answer)
    """)],
    hints=[
        "Three things happen on each day: rain, a look in the evening, a leak at night. In which order?",
        "In the first example the evening levels are 4, 2, 7, 10. How do you get from 4 to 2, and from 7 to 10?",
        "On each evening, the level must describe exactly what is in the barrel at that moment, and it is never negative.",
        "One number for the level and one for the answer. The level can fall, so it is not certain that the goal is ever reached.",
        "For each day: add the rain. If the level is high enough, remember the day and stop. Otherwise subtract the leak, but not below 0.",
        "`level = max(0, level - s)` is the night. It comes after the check in the evening.",
    ],
    proof="The loop follows the description step by step: rain, check, leak with a lower end of 0. So the level is right on every evening. The first day on which it reaches g ends the search, and all earlier days were checked and were too low. If the loop runs to the end, there is no such day.",
    complexity="O(n) time and O(1) memory besides the rain values.",
    failure="Letting the level become negative after dry days. The next rain would then first have to fill a hole that does not exist in reality.",
    transfer_q="The gardener may repair the leak once, on an evening of their choice. How could you find the earliest possible day then?",
)


def _rules(rng, i):
    m = rng.randint(3, 20)
    a, b = sorted((rng.randint(0, 12), rng.randint(0, 12)))
    c, d = (a, b) if rng.random() < 0.25 else sorted((rng.randint(0, 12), rng.randint(0, 12)))
    if i % 3 == 1:
        c, d = a, b + rng.randint(1, 3)
    if i % 3 == 2:
        c, d = min(a + 1, b), b
    return f"{m}\n{a} {b}\n{c} {d}\n"


exercise(
    id="B01-E20", slot="transfer", title="The old and the new parcel scale", family="b01-rule-disagreement", skill="test-design", level=800, minutes=18,
    statement="""
    A post office replaces its scale. The old one accepts parcels whose weight in grams is between `a` and `b`, with both ends included. According to its settings, the new one accepts weights between `c` and `d`, also with both ends included.

    You may put a single parcel with a whole number of grams from 0 to `m` on both scales. Print the smallest weight for which the two scales give different answers. If they give the same answer for every possible weight, print `same`.
    """,
    input="First line: `m`. Second line: `a` and `b`. Third line: `c` and `d`.",
    output="One integer or `same`.",
    constraints="0 ≤ m ≤ 10^18, 0 ≤ a ≤ b ≤ 10^18 and 0 ≤ c ≤ d ≤ 10^18",
    samples=["100\n10 50\n10 49\n", "40\n10 50\n10 60\n"],
    tests=["10\n0 5\n0 5\n", "10\n0 5\n1 5\n", "10\n2 4\n6 8\n", "10\n6 8\n2 4\n", "50\n10 50\n10 60\n", "51\n10 50\n10 60\n", "0\n0 0\n1 1\n", "5\n6 9\n7 9\n", "1000000000000000000\n1 999999999999999999\n1 1000000000000000000\n"],
    gen=_rules, n=12,
    solution="""
    m = int(input())
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    answer = "same"
    for weight in sorted([a, b + 1, c, d + 1]):
        old = a <= weight <= b
        new = c <= weight <= d
        if weight <= m and old != new:
            answer = weight
            break
    print(answer)
    """,
    oracle="""
    m = int(input())
    a, b = map(int, input().split())
    c, d = map(int, input().split())

    def first_only_in_first(p, q, r, s):
        if p < r:
            return p
        x = max(p, s + 1)
        return x if x <= q else None

    found = [x for x in (first_only_in_first(a, b, c, d), first_only_in_first(c, d, a, b)) if x is not None and x <= m]
    print(min(found) if found else "same")
    """,
    wrong=[("compares only the two lower ends", """
    m = int(input())
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    if a != c and min(a, c) <= m:
        print(min(a, c))
    else:
        print("same")
    """), ("names the last common weight at the upper end", """
    m = int(input())
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    if a != c:
        x = min(a, c)
    elif b != d:
        x = min(b, d)
    else:
        x = m + 1
    print(x if x <= m else "same")
    """), ("forgets that there is a largest parcel", """
    m = int(input())
    a, b = map(int, input().split())
    c, d = map(int, input().split())
    if a != c:
        print(min(a, c))
    elif b != d:
        print(min(b, d) + 1)
    else:
        print("same")
    """)],
    hints=[
        "For a single weight, when do the two scales give different answers? Write this as one condition.",
        "10–50 and 10–49 differ for the first time at 50. 10–50 and 10–60 differ for the first time at 51, not at 50.",
        "As the weight grows, the answer of a scale changes only twice: at the first accepted weight and at the first weight that is too heavy.",
        "There can be 10^18 weights, so you cannot try them all. Which four are worth trying?",
        "Put the four places where an answer changes in increasing order. The first one that is allowed and at which the scales differ is the result. If there is none, print same.",
        "For the old scale, the two places are `a` and `b + 1`.",
    ],
    proof="Below all four places a, b + 1, c, d + 1 both scales refuse, so they agree. Between two neighbouring places neither answer changes. So if the scales differ at some weight, they already differ at the last such place at or below it. Therefore the smallest difference lies at one of the four places, and checking these in increasing order finds it.",
    complexity="O(1) time and space, however large m is.",
    failure="Giving the end `b` instead of `b + 1`. At b itself both scales still accept the parcel.",
    transfer_q="Each scale now accepts three separate ranges of weights. How many weights do you have to try at most?",
)


def _bracelet(rng, i):
    n = rng.randint(1, 9)
    text = "".join(rng.choice("ab" if i % 2 else "abc") for _ in range(n))
    m = rng.randint(1, min(n, 4))
    start = rng.randrange(n)
    part = "".join((text + text)[start + j] if rng.random() < 0.7 else "?" for j in range(m))
    return f"{text}\n{part}\n"


exercise(
    id="B01-E21", slot="transfer", title="A stencil on a bracelet", family="b01-bracelet-stencil", skill="nested-loops", level=800, minutes=18,
    statement="""
    The letters of a bracelet form a closed circle: after the last letter comes the first one again. A stencil is laid on it. The stencil shows letters and holes. A hole is written as `?` and fits any letter. A letter on the stencil fits only the same letter on the bracelet.

    At how many starting places on the bracelet does the whole stencil fit? It always lies in the reading direction and is never turned over.
    """,
    input="First line: the letters of the bracelet, starting anywhere. Second line: the stencil.",
    output="One integer, the number of starting places.",
    constraints="The bracelet has 1 to 1000 small letters. The stencil has at least 1 character, consists of small letters and `?`, and is not longer than the bracelet.",
    samples=["abcab\nab\n", "abca\na?b\n"],
    tests=["a\n?\n", "a\nb\n", "aaaa\naa\n", "abab\nba?a\n", "abcd\nda\n", "abc\n???\n", "abcabc\ncab\n", "xyz\nzyx\n"],
    gen=_bracelet, n=12,
    solution="""
    ring = input()
    stencil = input()
    n = len(ring)
    places = 0
    for start in range(n):
        fits = True
        for j in range(len(stencil)):
            letter = ring[(start + j) % n]
            if stencil[j] != "?" and stencil[j] != letter:
                fits = False
                break
        if fits:
            places += 1
    print(places)
    """,
    oracle="""
    from fnmatch import fnmatchcase
    ring = input()
    stencil = input()
    count = 0
    for _ in ring:
        count += fnmatchcase(ring, stencil + "*")
        ring = ring[1:] + ring[0]
    print(count)
    """,
    wrong=[("treats the bracelet as a straight line", """
    ring = input()
    s = input()
    total = 0
    for start in range(len(ring) - len(s) + 1):
        total += all(q == "?" or q == ch for q, ch in zip(s, ring[start:]))
    print(total)
    """), ("treats the hole like a letter", """
    ring = input()
    s = input()
    n = len(ring)
    total = 0
    for start in range(n):
        total += all(s[j] == ring[(start + j) % n] for j in range(len(s)))
    print(total)
    """), ("is satisfied if a single letter fits", """
    ring = input()
    s = input()
    n = len(ring)
    total = 0
    for start in range(n):
        total += any(s[j] == "?" or s[j] == ring[(start + j) % n] for j in range(len(s)))
    print(total)
    """)],
    hints=[
        "How many starting places are there on a closed bracelet with 5 letters? Do not forget the last one.",
        "For `abcab` and `ab` the stencil fits at the first and at the fourth letter. If it lies on the last letter, its second place is the first letter of the bracelet.",
        "A place counts only if *every* character of the stencil fits. A single one that does not is enough to rule it out.",
        "Two nested loops: one over the starting places, one over the stencil. No copy of the bracelet is needed.",
        "For each starting place, assume that it fits. Compare the stencil character by character and skip the holes. If one does not fit, the assumption is wrong. Count the places that are left.",
        "After the last letter you go on at the start again: `ring[(start + j) % n]`.",
    ],
    proof="Character j of the stencil lies on the letter j places after the start, and on the circle that is position (start + j) mod n. The inner loop rejects a start exactly if a character that is not a hole differs from its letter. So exactly the starts that fit are counted, and each of the n starts is tried once.",
    complexity="O(n · m) time for a bracelet of n letters and a stencil of m characters, at most a million comparisons here. O(1) extra memory.",
    failure="Letting the stencil end at the last letter, as in a straight line. All places at which it reaches across the join are then missing.",
    transfer_q="The bracelet can also be put on the other way round, so that it is read backwards. How do you count the places then without counting anything twice?",
)


def _receipt(rng, i):
    n = rng.randint(1, 5)
    names = ["tea", "milk", "oatmeal", "jam", "blackcurrants", "rye", "a"]
    return f"{n}\n" + "".join(f"{rng.choice(names)} {rng.choice([0, 3, 12, 45, 100, 950, 2500])}\n" for _ in range(n))


exercise(
    id="B01-E22", slot="reserve", title="A receipt with straight edges", family="b01-aligned-receipt", skill="io-contract", level=750, minutes=15,
    statement="""
    A till prints one line per item and at the end a line with the word `total` and the sum of all prices. The receipt should look tidy: all names begin at the left edge, and all prices end at the same place on the right.

    The longest name and the longest price decide the width. Exactly one space stands between the column of names and the column of prices. The line with the total also counts when the widths are worked out.
    """,
    input="First line `n`. Then `n` lines with a name without spaces and a price as a whole number.",
    output="`n + 1` lines in the described form. All lines have the same length.",
    constraints="1 ≤ n ≤ 200. Names have 1 to 20 small letters. 0 ≤ price ≤ 10^9.",
    samples=["3\nmilk 120\nblackcurrants 1450\ntea 9\n", "1\na 5\n"],
    tests=["2\ntea 500\nrye 500\n", "1\nblackcurrants 0\n", "2\na 0\nb 0\n", "3\na 99\nbb 1\nccc 900\n", "2\ntotals 1000000000\nx 1\n"],
    gen=_receipt, n=9,
    solution="""
    n = int(input())
    names = []
    prices = []
    for _ in range(n):
        name, price = input().split()
        names.append(name)
        prices.append(int(price))
    names.append("total")
    prices.append(sum(prices))
    name_width = max(len(name) for name in names)
    price_width = max(len(str(price)) for price in prices)
    for name, price in zip(names, prices):
        print(name.ljust(name_width) + " " + str(price).rjust(price_width))
    """,
    oracle="""
    import sys
    data = sys.stdin.read().split()[1:]
    rows = [(data[i], data[i + 1]) for i in range(0, len(data), 2)]
    rows.append(("total", str(sum(int(p) for _, p in rows))))
    left = sorted(len(a) for a, _ in rows)[-1]
    right = sorted(len(b) for _, b in rows)[-1]
    for a, b in rows:
        gap = (left - len(a)) + 1 + (right - len(b))
        sys.stdout.write(a + " " * gap + b + "\\n")
    """,
    wrong=[("leaves the total out of the widths", """
    n = int(input())
    rows = [input().split() for _ in range(n)]
    w = max(len(r[0]) for r in rows)
    p = max(len(r[1]) for r in rows)
    for a, b in rows:
        print(a.ljust(w) + " " + b.rjust(p))
    print("total".ljust(w) + " " + str(sum(int(r[1]) for r in rows)).rjust(p))
    """), ("lets the prices begin at the same place instead of ending there", """
    n = int(input())
    rows = [input().split() for _ in range(n)]
    rows.append(["total", str(sum(int(r[1]) for r in rows))])
    w = max(len(r[0]) for r in rows)
    for a, b in rows:
        print(a.ljust(w) + " " + b)
    """), ("puts exactly one space after every name", """
    n = int(input())
    total = 0
    for _ in range(n):
        a, b = input().split()
        total += int(b)
        print(a, b)
    print("total", total)
    """)],
    hints=[
        "When can you print the first line at the earliest? What do you have to know before that?",
        "For `a 5` the lines are `a     5` and `total 5`. The name a gets four spaces to fill it up, and then comes the one space between the columns.",
        "Every line has the length: width of the names + 1 + width of the prices.",
        "One list for the names and one for the prices. Put the total in both of them before you work out the widths.",
        "Read everything. Attach the total. Find both widths. For each line, fill the name up on the right and the price up on the left, and print.",
        "`name.ljust(w)` fills up with spaces on the right, `text.rjust(w)` on the left.",
    ],
    proof="Both widths are the largest lengths over all n + 1 lines, so every name and every price fits into its column. Filling up the name on the right and the price on the left makes the names begin and the prices end at the same places. The single space separates the columns, so all lines have the same length.",
    complexity="O(n) time and memory for bounded name lengths. The output cannot begin before the last line has been read.",
    failure="Working out the width of the prices without the total. The sum often has one digit more than every single price.",
    transfer_q="The receipt is very long, and you may read the input only once and keep nothing. What would have to be fixed in advance?",
)

exercise(
    id="B01-E23", slot="reserve", title="The pump that has to rest", family="b01-work-rest-cycle", skill="integer-division", level=750, minutes=14,
    statement="""
    A pump runs for `x` minutes, then rests for `y` minutes to cool down, then runs for `x` minutes again, and so on without end. It starts running at the beginning of the first minute.

    For how many of the first `n` minutes is it running?
    """,
    input="Three integers `n`, `x` and `y` on one line.",
    output="One integer, the number of minutes in which the pump is running.",
    constraints="0 ≤ n ≤ 10^15, 1 ≤ x ≤ 1000 and 0 ≤ y ≤ 1000",
    samples=["10 3 2\n", "4 3 2\n"],
    tests=["0 5 5\n", "2 3 2\n", "3 3 2\n", "5 3 2\n", "6 3 2\n", "7 1 0\n", "1000000000000000 7 13\n", "1000000000000000 1000 999\n", "9 1 8\n"],
    gen=lambda rng, i: f"{rng.randint(0, 40)} {rng.randint(1, 6)} {rng.randint(0, 6)}\n", n=11,
    solution="""
    n, x, y = map(int, input().split())
    cycle = x + y
    full = n // cycle
    rest = n % cycle
    print(full * x + min(rest, x))
    """,
    oracle="""
    n, x, y = map(int, input().split())
    # For each running minute inside a cycle, count how often it occurs among the first n minutes.
    print(sum((n - j + x + y - 1) // (x + y) for j in range(min(x, n))))
    """,
    wrong=[("forgets the cycle that has only begun", """
    n, x, y = map(int, input().split())
    print(n // (x + y) * x)
    """), ("counts every minute of the last cycle", """
    n, x, y = map(int, input().split())
    print(n // (x + y) * x + n % (x + y))
    """), ("uses decimal shares", """
    n, x, y = map(int, input().split())
    print(round(n * x / (x + y)))
    """)],
    hints=[
        "Draw the first 10 minutes for x = 3 and y = 2, with R for running and a dot for resting. What repeats?",
        "The picture is RRR..RRR.. and that makes 6. For the first 4 minutes, RRR. makes 3.",
        "The minutes consist of full rounds and at most one round that has only begun. Each full round brings exactly x running minutes.",
        "No loop over the minutes. There can be a million billion of them. Quotient and remainder are enough.",
        "Length of a round: x + y. Number of full rounds: quotient. The begun round gives its first minutes, but at most x of them.",
        "The begun round contributes `min(rest, x)`.",
    ],
    proof="Write n = q·(x + y) + r with 0 ≤ r < x + y. Each of the q full rounds has x running minutes. In the round that has begun, the pump runs in the first x minutes, and only r of its minutes have passed, so it adds min(r, x). The sum is the answer.",
    complexity="O(1) time and space, for any n.",
    failure="Adding the whole remainder. If r is larger than x, it already contains resting minutes.",
    transfer_q="How many minutes must you wait until the pump has been running for w minutes in total? Watch out for the case where w is a multiple of x.",
)

exercise(
    id="B01-E24", slot="reserve", title="Dance partners of similar height", family="b01-closest-heights", skill="nested-loops", level=800, minutes=15,
    statement="""
    A dance school wants to form a pair whose heights differ as little as possible. The heights of all children are known in millimetres.

    Print the smallest difference in height between two different children. Print also how many pairs of children have exactly this difference. A pair of children is the same pair whichever of the two you name first.
    """,
    input="First line `n`. Second line `n` integers, the heights in any order.",
    output="Two integers separated by a space: the smallest difference and the number of pairs with it.",
    constraints="2 ≤ n ≤ 1000 and 1 ≤ height ≤ 10^6",
    samples=["5\n1310 1250 1325 1400 1265\n", "4\n1200 1200 1300 1200\n"],
    tests=["2\n5 9\n", "2\n7 7\n", "3\n1 2 3\n", "5\n4 4 4 4 4\n", "3\n10 1 20\n", "4\n1 1000000 999999 2\n", "6\n3 8 3 8 5 1\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n{' '.join(str(rng.randint(1, 40 if i % 2 else 200)) for _ in range(n))}\n")(rng.randint(2, 9) if i < 10 else 250), n=11,
    solution="""
    n = int(input())
    heights = list(map(int, input().split()))
    smallest = abs(heights[0] - heights[1])
    pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            gap = abs(heights[i] - heights[j])
            if gap < smallest:
                smallest = gap
                pairs = 1
            elif gap == smallest:
                pairs += 1
    print(smallest, pairs)
    """,
    oracle="""
    from collections import Counter
    n = int(input())
    count = Counter(map(int, input().split()))
    same = sum(k * (k - 1) // 2 for k in count.values())
    if same:
        print(0, same)
    else:
        a = sorted(count)
        gaps = [y - x for x, y in zip(a, a[1:])]
        print(min(gaps), gaps.count(min(gaps)))
    """,
    wrong=[("compares only children who are next to each other in the list", """
    n = int(input())
    a = list(map(int, input().split()))
    gaps = [abs(x - y) for x, y in zip(a, a[1:])]
    print(min(gaps), gaps.count(min(gaps)))
    """), ("counts each pair twice", """
    n = int(input())
    a = list(map(int, input().split()))
    gaps = [abs(a[i] - a[j]) for i in range(n) for j in range(n) if i != j]
    print(min(gaps), gaps.count(min(gaps)))
    """), ("does not start the count again for a smaller difference", """
    n = int(input())
    a = list(map(int, input().split()))
    smallest = abs(a[0] - a[1])
    pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            gap = abs(a[i] - a[j])
            if gap <= smallest:
                smallest = gap
                pairs += 1
    print(smallest, pairs)
    """)],
    hints=[
        "How many pairs are there with 4 children? Write them all down once.",
        "For 1200, 1200, 1300, 1200 the smallest difference is 0. Three pairs have it, not six.",
        "After each pair you looked at, you know the smallest difference so far and how many of the pairs so far have it.",
        "Two loops for the pairs, one number for the smallest difference and one for the count.",
        "For each pair: work out the difference. If it is smaller than the best so far, keep it and set the count to 1. If it is equal, count one more.",
        "The inner loop begins at `i + 1`. `abs(x)` gives the size of a number without its sign.",
    ],
    proof="Every pair of children is looked at exactly once, because j is always larger than i. A smaller difference replaces the old one and begins the count at 1. An equal one adds 1. So after each step both numbers are right for the pairs seen so far, and at the end for all pairs. The start value is the difference of the first pair, which is counted when the loop reaches it.",
    complexity="O(n²) time, about 500,000 pairs for n = 1000, and O(1) extra memory. Sorting first would allow O(n log n).",
    failure="Keeping the old count when a smaller difference appears. The pairs counted before no longer have the smallest difference.",
    transfer_q="With a million children, comparing all pairs is too slow. If you sort the heights, which pairs can still have the smallest difference?",
)

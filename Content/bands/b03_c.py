"""Band B03 (1000-1199), sealed exercises E13-E24."""
from authoring import exercise


def gen_signs(rng, i):
    n = rng.randint(1, 5)
    return f"{n}\n" + "".join("".join(rng.choice("abcd") for _ in range(rng.randint(1, 6))) + "\n" for _ in range(n))


exercise(
    id="B03-E13", slot="checkpoint", title="Letters for the cinema", family="sign-letters-max-need", skill="frequency-map", level=1010, minutes=16,
    statement="""
    An old cinema has a board with plastic letters. Each evening the text of the previous evening is taken down and a new one is put up. Letters are never thrown away, so they can be used again on every later evening.

    At the start the cinema owns no letters. Each evening it buys exactly those letters it is still missing for that evening's text. You know all texts in order. How many letters does the cinema buy in total?
    """,
    input="First line: `n`. Then `n` lines, each a text of lowercase letters without spaces.", output="The total number of letters bought.",
    constraints="1 ≤ n ≤ 10,000, all texts together have at most 200,000 letters",
    samples=["3\nmoon\nnoon\nroom\n"], tests=["1\na\n", "2\naaa\naa\n", "2\naa\naaa\n", "3\nabc\nabc\ncab\n", "4\nab\ncd\nab\nabcd\n", "2\nzzz\nyyy\n", "3\nab\nb\nabb\n"],
    gen=gen_signs, n=12,
    solution=r"""
    n = int(input())
    owned = {}
    for _ in range(n):
        need = {}
        for letter in input().strip():
            need[letter] = need.get(letter, 0) + 1
        for letter, amount in need.items():
            if amount > owned.get(letter, 0):
                owned[letter] = amount
    print(sum(owned.values()))
    """,
    oracle=r"""
    n = int(input())
    box = []
    bought = 0
    for _ in range(n):
        free = list(box)
        for letter in input().strip():
            if letter in free:
                free.remove(letter)
            else:
                box.append(letter)
                bought += 1
    print(bought)
    """,
    wrong=[("buys all letters of every text", r"""
    n = int(input())
    print(sum(len(input().strip()) for _ in range(n)))
    """), ("compares only with the text of the evening before", r"""
    n = int(input())
    before = ""
    total = 0
    for _ in range(n):
        text = input().strip()
        for c in set(text):
            total += max(0, text.count(c) - before.count(c))
        before = text
    print(total)
    """), ("buys each different letter once", r"""
    n = int(input())
    seen = set()
    for _ in range(n):
        seen |= set(input().strip())
    print(len(seen))
    """)],
    hints=[
        "How many copies of the letter o does the cinema own after `moon`? How many must it buy for `noon`?",
        "moon needs m, o, o, n: four letters. noon needs a second n: one more. room needs an r: one more. Total: 6.",
        "After some evenings, the cinema owns of each letter exactly as many as the most demanding text so far needed.",
        "One map for the letters owned, and a small fresh map for the needs of each text.",
        "For each text, count its letters. For every letter that is needed more often than it is owned, raise the owned number to the need. At the end add up the owned numbers.",
        "The update is `if amount > owned.get(letter, 0): owned[letter] = amount`. Why is it not `+=`?",
    ],
    proof="Look at one letter. Before an evening the cinema owns some number c of it. If the text needs a ≤ c, nothing is bought. If a > c, it buys a − c and then owns a. So after each evening it owns the maximum need so far. Letters are only collected, so the number bought equals the number owned at the end, summed over all letters.",
    complexity="O(total length) time, at most 26 entries per map. Direct: keep the box as a plain list and search it for every letter. That is fine for short texts and slows down only when the box holds thousands of letters.",
    failure="Comparing with the previous evening only. Letters bought weeks ago are still in the box.",
    transfer_q="Letters may now be lost: after each evening exactly one copy of the most used letter breaks. Can you still compute the total from the maxima alone?",
)


def gen_lights(rng, i):
    n = rng.randint(1, 4)
    top = 12 if i % 3 else 60
    return f"{n} {rng.randint(0, 300)}\n{' '.join(str(rng.randint(1, top)) for _ in range(n))}\n"


exercise(
    id="B03-E14", slot="checkpoint", title="When all the lighthouses flash", family="joint-flashes", skill="gcd-divisibility", level=1070, minutes=18,
    statement="""
    Along a coast stand `n` lighthouses. Lighthouse `i` flashes every `p[i]` seconds. At second 0 all of them flash at the same moment. After that each one follows its own rhythm.

    A sailor watches from second 0 to second `t`, both included. How many times does the sailor see **all** lighthouses flash in the same second?
    """,
    input="First line: `n` and `t`. Second line: `n` integers `p[i]`.", output="The number of seconds in which all lighthouses flash.",
    constraints="1 ≤ n ≤ 100,000, 0 ≤ t ≤ 10^15, 1 ≤ p[i] ≤ 10^9",
    samples=["2 60\n6 10\n"],
    tests=["1 0\n5\n", "1 10\n1\n", "3 30\n2 3 5\n", "3 29\n2 3 5\n", "2 100\n7 7\n", "2 1000000000000000\n999999937 999999929\n", "3 1000000000000000\n1000000000 500000000 250000000\n",
           "4 1000000000000000\n1000 999 998 997\n", "2 36\n4 9\n"],
    gen=gen_lights, n=12,
    solution=r"""
    from math import gcd

    n, t = map(int, input().split())
    together = 1
    for period in map(int, input().split()):
        together = together // gcd(together, period) * period
        if together > t:
            break
    print(t // together + 1)
    """,
    oracle=r"""
    n, t = map(int, input().split())
    periods = list(map(int, input().split()))
    if t <= 2000:
        print(sum(all(s % p == 0 for p in periods) for s in range(t + 1)))
    else:
        # highest power of each prime over all periods
        highest = {}
        for p in periods:
            q = 2
            while q * q <= p:
                e = 0
                while p % q == 0:
                    p //= q
                    e += 1
                if e:
                    highest[q] = max(highest.get(q, 0), e)
                q += 1
            if p > 1:
                highest[p] = max(highest.get(p, 0), 1)
        step = 1
        for q, e in highest.items():
            step *= q ** e
        print(len(range(0, t + 1, step)))
    """,
    wrong=[("multiplies all periods", r"""
    n, t = map(int, input().split())
    step = 1
    for p in map(int, input().split()):
        step *= p
    print(t // step + 1)
    """), ("forgets the flash at second 0", r"""
    from math import gcd
    n, t = map(int, input().split())
    step = 1
    for p in map(int, input().split()):
        step = step // gcd(step, p) * p
    print(t // step)
    """), ("uses the greatest common divisor as the common rhythm", r"""
    from math import gcd
    n, t = map(int, input().split())
    g = 0
    for p in map(int, input().split()):
        g = gcd(g, p)
    print(t // g + 1)
    """)],
    hints=[
        "In which seconds does a single lighthouse flash? What must be true for a second in which two of them flash?",
        "Periods 6 and 10. The first flashes at 0, 6, 12, 18, 24, 30, the second at 0, 10, 20, 30. They meet at 0, 30, 60, not only at 60.",
        "All flash at second s exactly when every period divides s. These seconds are the multiples of one number.",
        "One integer is enough: the common rhythm of the lighthouses handled so far.",
        "Start with rhythm 1. For each period replace the rhythm by the smallest number that both divide. If it gets larger than t, only second 0 is left. Finally count the multiples from 0 to t.",
        "The new rhythm is `together // gcd(together, period) * period`. The number of multiples from 0 to t is `t // together + 1`.",
    ],
    proof="All flash at second s exactly when every p[i] divides s, which means that their least common multiple M divides s. Taking the lcm step by step gives M. The multiples of M from 0 to t are 0, M, 2M, …, and there are ⌊t/M⌋ + 1 of them. If an intermediate lcm exceeds t, then M does too, and the only common second is 0.",
    complexity="O(n log V) time for periods up to V. Direct: check every second, t·n steps, fine for t of a few thousand and impossible for 10^15. In C++ and Rust the product can overflow even though t fits: test `together / g > t / period` before multiplying.",
    failure="Multiplying the periods. For 6 and 10 this gives 60 and misses second 30.",
    transfer_q="The lighthouses do not start together: lighthouse i flashes first at second s[i]. Can it happen that they never flash in the same second? Find a small example.",
)


def gen_supplier(rng, i):
    n = rng.randint(1, 8)
    row = lambda: " ".join(str(rng.randint(0, 9)) for _ in range(n))
    return f"{n} {rng.randint(0, 8)}\n{row()}\n{row()}\n"


def _long_supplier():
    import random
    rng = random.Random(4)
    n = 1500
    a = [rng.randint(0, 10**9) for _ in range(n)]
    b = [rng.randint(0, 10**9) for _ in range(n)]
    return f"{n} 1000000000\n{' '.join(map(str, a))}\n{' '.join(map(str, b))}\n"


exercise(
    id="B03-E15", slot="checkpoint", title="One change of supplier", family="switch-supplier-once", skill="prefix-sums", level=1110, minutes=20,
    statement="""
    A bakery needs flour on each of the next `n` days. Supplier A would charge `a[i]` on day i, supplier B would charge `b[i]`. The bakery buys from A on the first `k` days and from B on all remaining days. It may choose `k` from 0 to `n`, so it can also use a single supplier for the whole time.

    If both suppliers are used, a fee `f` is due once. Find the smallest total cost. If several values of `k` lead to it, choose the smallest `k`.
    """,
    input="First line: `n` and `f`. Second line: `a[1]` … `a[n]`. Third line: `b[1]` … `b[n]`.", output="Two integers: the smallest cost and the chosen `k`.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ f, a[i], b[i] ≤ 10^9",
    samples=["4 2\n1 2 9 9\n8 8 3 1\n"],
    tests=["1 5\n3\n4\n", "1 5\n4\n3\n", "2 100\n1 50\n50 1\n", "3 0\n1 1 1\n1 1 1\n", "2 3\n0 5\n5 0\n", "3 1\n5 5 5\n5 5 4\n", "2 0\n0 0\n0 0\n", "3 4\n2 2 2\n4 2 4\n", _long_supplier()],
    gen=gen_supplier, n=13,
    solution=r"""
    n, fee = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))

    cost = sum(b)
    best = cost
    best_k = 0
    for k in range(1, n + 1):
        cost += a[k - 1] - b[k - 1]
        total = cost + (fee if k < n else 0)
        if total < best:
            best = total
            best_k = k
    print(best, best_k)
    """,
    oracle=r"""
    n, f = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    options = []
    for k in range(n + 1):
        extra = f if a[:k] and b[k:] else 0
        options.append((sum(a[:k]) + sum(b[k:]) + extra, k))
    print(*min(options))
    """,
    wrong=[("charges the fee even with a single supplier", r"""
    n, f = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    c = sum(b)
    best = (c + f, 0)
    for k in range(1, n + 1):
        c += a[k - 1] - b[k - 1]
        best = min(best, (c + f, k))
    print(*best)
    """), ("never considers buying only from A", r"""
    n, f = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    c = sum(b)
    best = (c, 0)
    for k in range(1, n):
        c += a[k - 1] - b[k - 1]
        best = min(best, (c + f, k))
    print(*best)
    """), ("switches on the first day on which B is cheaper", r"""
    n, f = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    k = 0
    while k < n and a[k] <= b[k]:
        k += 1
    print(sum(a[:k]) + sum(b[k:]) + (f if 0 < k < n else 0), k)
    """)],
    hints=[
        "How many different plans are there altogether? What does a plan cost?",
        "a = 1 2 9 9, b = 8 8 3 1, fee 2. For k = 2: 1 + 2 from A, 3 + 1 from B, plus 2. That is 9. For k = 0 it is 20.",
        "The plans k − 1 and k differ on a single day. Apart from the fee, only that day's price changes.",
        "One running cost is enough. You can also keep two lists: totals of A from the left and totals of B from the right.",
        "Start with everything from B. For k = 1 to n move day k from B to A by adding a[k] − b[k]. Add the fee only for comparison and only if both suppliers are used. Keep the first best k.",
        "The fee belongs to the comparison, not to the running cost: `total = cost + (fee if k < n else 0)`.",
    ],
    proof="For each k the running cost equals the sum of the first k prices of A and the remaining prices of B, because moving day k replaces b[k] by a[k]. The fee is added exactly when both parts are non-empty, that is 0 < k < n. All n + 1 plans are compared by rising k and replaced only by strictly cheaper ones, so the result is the cheapest plan with the smallest k.",
    complexity="O(n) time. Direct: add up both parts again for every k, about n² steps. For a month of 30 days that is 900 steps and perfectly fine, for 200,000 days it is 4 · 10^10. Costs reach 2 · 10^14 and need 64 bits.",
    failure="Changing at the first day on which B is cheaper. One cheap day of B does not pay for the expensive days after it.",
    transfer_q="The bakery may now change back to A once, with a second fee. How many plans are there now, and what would you keep while walking through the days?",
)


def gen_strips(rng, i):
    n = rng.randint(1, 7)
    return f"{n} {rng.randint(0, 14)}\n{' '.join(str(rng.randint(1, 5)) for _ in range(n))}\n"


def _many_strips():
    import random
    rng = random.Random(9)
    return f"250 1100\n{' '.join(str(rng.randint(1, 12)) for _ in range(250))}\n"


exercise(
    id="B03-E16", slot="checkpoint", title="One wall socket", family="chained-power-strips", skill="greedy-choice", level=1060, minutes=17,
    statement="""
    A workshop has a single wall socket and `d` devices that must all be powered at the same time. In the cupboard lie `n` power strips. Strip `i` has `s[i]` sockets and one plug of its own. A plug fits into the wall or into any free socket of another strip.

    What is the smallest number of strips needed so that every device has a socket? Print `-1` if even all strips together are not enough.
    """,
    input="First line: `n` and `d`. Second line: `n` integers `s[i]`.", output="The smallest number of strips, or `-1`.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ d ≤ 10^9, 1 ≤ s[i] ≤ 10^6",
    samples=["4 8\n3 6 2 4\n", "2 9\n4 4\n"],
    tests=["1 0\n5\n", "1 1\n5\n", "1 2\n1\n", "3 2\n1 1 2\n", "2 7\n4 4\n", "2 6\n6 5\n", "2 1000000000\n1000000 1000000\n", "5 5\n2 2 2 2 2\n", _many_strips()],
    gen=gen_strips, n=13,
    solution=r"""
    n, devices = map(int, input().split())
    strips = sorted(map(int, input().split()), reverse=True)
    sockets = 1
    used = 0
    for strip in strips:
        if sockets >= devices:
            break
        sockets += strip - 1
        used += 1
    print(used if sockets >= devices else -1)
    """,
    oracle=r"""
    n, d = map(int, input().split())
    strips = list(map(int, input().split()))
    NEG = -1
    # most[k] = most free sockets with exactly k strips, built in the given order
    most = [1] + [NEG] * n
    for s in strips:
        for k in range(n, 0, -1):
            if most[k - 1] > 0:
                most[k] = max(most[k], most[k - 1] + s - 1)
    fit = [k for k in range(n + 1) if most[k] >= d]
    print(fit[0] if fit else -1)
    """,
    wrong=[("forgets that every strip occupies a socket", r"""
    n, d = map(int, input().split())
    total = used = 0
    for s in sorted(map(int, input().split()), reverse=True):
        if total >= d:
            break
        total += s
        used += 1
    print(used if total >= d else -1)
    """), ("uses the strips in the order of the cupboard", r"""
    n, d = map(int, input().split())
    free = 1
    used = 0
    for s in map(int, input().split()):
        if free >= d:
            break
        free += s - 1
        used += 1
    print(used if free >= d else -1)
    """), ("always plugs in at least one strip", r"""
    n, d = map(int, input().split())
    a = sorted(map(int, input().split()), reverse=True)
    free, used = a[0], 1
    while free < d and used < n:
        free += a[used] - 1
        used += 1
    print(used if free >= d else -1)
    """)],
    hints=[
        "How many devices can you power without any strip? What does one strip with 4 sockets change?",
        "Strips 3, 6, 2, 4 and 8 devices. With the 6 you have 6 free sockets. Adding the 4 costs one of them and brings four: 9. So two strips are enough.",
        "With a certain choice of strips, the number of free sockets is 1 plus the sum of (s − 1). The way they are chained does not matter.",
        "A sorted list and one counter for free sockets.",
        "Start with one free socket. While that is not enough, plug in the strip that brings the largest gain. If you run out of strips, print −1.",
        "Each strip changes the counter by `strip - 1`. Check `sockets >= devices` *before* taking the next one, so that 0 strips are possible.",
    ],
    proof="Each strip takes one free socket and brings s of them, so with a set of strips there are 1 + Σ(s − 1) free sockets, whatever the order. No gain is negative. For a fixed number k, exchanging a chosen strip for a larger unused one never lowers the sum, so the k largest strips are best. The loop finds the smallest k for which they are enough, starting with k = 0.",
    complexity="O(n log n) time for sorting. Direct: try every selection, 2ⁿ of them, fine for up to 20 strips and a good test. For 200,000 strips only the exchange argument helps.",
    failure="Adding up the sockets of all strips without subtracting the plug each strip needs itself.",
    transfer_q="Each strip now has a price, and you want to spend as little as possible instead of using few strips. Why does the exchange argument break?",
)


def gen_table(rng, i):
    n = rng.randint(2, 6)
    s = rng.sample(range(1, 20), n)
    return f"{n} {rng.randint(1, 4)} {rng.randint(0, 25)}\n{' '.join(map(str, s))}\n"


def _long_table():
    import random
    rng = random.Random(21)
    s = rng.sample(range(1, 10**6), 900)
    return f"900 7 20000\n{' '.join(map(str, s))}\n"


exercise(
    id="B03-E17", slot="checkpoint", title="Table tennis after work", family="winner-stays-table", skill="stack-queue", level=1120, minutes=22,
    statement="""
    Colleagues share one table. They line up in the given order, and the first two start. Everybody has a different strength, and the stronger player always wins.

    After each game the loser goes to the end of the line. The winner stays and plays against the next person from the front. But nobody may block the table: whoever has won `w` games **in a row** must leave as well and stands in line behind the loser of that game. Then the next two people from the front play.

    After exactly `m` games, how many games has each person played?
    """,
    input="First line: `n`, `w` and `m`. Second line: the strengths of the `n` people in the order of the line.", output="`n` integers: the games played by each person, in the order of the input.",
    constraints="2 ≤ n ≤ 100,000, 1 ≤ w ≤ 10^9, 0 ≤ m ≤ 200,000, strengths are different, from 1 to 10^9",
    samples=["4 2 5\n5 9 3 7\n"],
    tests=["2 1 5\n1 2\n", "2 3 0\n8 4\n", "3 1 6\n3 2 1\n", "3 1000000000 7\n1 2 3\n", "5 2 9\n1 2 3 4 5\n", "4 3 11\n9 1 2 8\n", "2 2 7\n5 6\n", _long_table()],
    gen=gen_table, n=13,
    solution=r"""
    from collections import deque

    n, w, m = map(int, input().split())
    strength = list(map(int, input().split()))
    line = deque(range(n))
    played = [0] * n
    at_table = None
    streak = 0
    for _ in range(m):
        if at_table is None:
            at_table = line.popleft()
            streak = 0
        challenger = line.popleft()
        played[at_table] += 1
        played[challenger] += 1
        if strength[at_table] > strength[challenger]:
            loser = challenger
            streak += 1
        else:
            loser = at_table
            at_table = challenger
            streak = 1
        line.append(loser)
        if streak == w:
            line.append(at_table)
            at_table = None
    print(*played)
    """,
    oracle=r"""
    import heapq
    n, w, m = map(int, input().split())
    strength = list(map(int, input().split()))
    # everybody holds a ticket; the smallest waiting ticket is always next
    waiting = [(i, i) for i in range(n)]
    fresh = n
    games = [0] * n
    table, wins = [], {}
    for _ in range(m):
        while len(table) < 2:
            table.append(heapq.heappop(waiting)[1])
        for p in table:
            games[p] += 1
        winner = max(table, key=lambda p: strength[p])
        loser = min(table, key=lambda p: strength[p])
        wins[winner] = wins.get(winner, 0) + 1
        wins[loser] = 0
        leaving = [loser]
        if wins[winner] == w:
            leaving.append(winner)
            wins[winner] = 0
        for p in leaving:
            table.remove(p)
            heapq.heappush(waiting, (fresh, p))
            fresh += 1
    print(*games)
    """,
    wrong=[("ignores the limit of wins in a row", r"""
    from collections import deque
    n, w, m = map(int, input().split())
    s = list(map(int, input().split()))
    q = deque(range(n))
    g = [0] * n
    king = q.popleft()
    for _ in range(m):
        c = q.popleft()
        g[king] += 1
        g[c] += 1
        if s[c] > s[king]:
            king, c = c, king
        q.append(c)
    print(*g)
    """), ("puts the winner in line before the loser", r"""
    from collections import deque
    n, w, m = map(int, input().split())
    s = list(map(int, input().split()))
    q = deque(range(n))
    g = [0] * n
    king, streak = None, 0
    for _ in range(m):
        if king is None:
            king, streak = q.popleft(), 0
        c = q.popleft()
        g[king] += 1
        g[c] += 1
        if s[king] > s[c]:
            streak += 1
        else:
            king, c, streak = c, king, 1
        if streak == w:
            q.append(king)
            king = None
        q.append(c)
    print(*g)
    """), ("lets a new winner inherit the old series", r"""
    from collections import deque
    n, w, m = map(int, input().split())
    s = list(map(int, input().split()))
    q = deque(range(n))
    g = [0] * n
    king, streak = None, 0
    for _ in range(m):
        if king is None:
            king, streak = q.popleft(), 0
        c = q.popleft()
        g[king] += 1
        g[c] += 1
        if s[c] > s[king]:
            king, c = c, king
        streak += 1
        q.append(c)
        if streak >= w:
            q.append(king)
            king = None
    print(*g)
    """)],
    hints=[
        "What do you have to know before each game? Who stands where, and one more fact about the person at the table.",
        "Strengths 5 9 3 7, w = 2. Game 1: 9 beats 5. Game 2: 9 beats 3 and has two wins in a row. The line is now 7, 5, 3, 9. Game 3: 7 against 5.",
        "The line always holds everybody who is not at the table, in the order in which they will play.",
        "People leave at the front and join at the end. A structure that is quick at both ends fits. A plain Python list has to move everybody forward each time.",
        "Repeat m times: if the table is empty, take the first person as the table player with no wins. Take the challenger. Count the game for both. The loser joins the line. Update the series. If it reaches w, the winner joins the line too and the table is empty.",
        "When the challenger wins, the new series starts at 1, not at 0 and not at the old value plus one.",
    ],
    proof="The program keeps three facts: the person at the table, the length of that person's current series, and the line in order. Each game changes them exactly as the rules say: the loser is appended first, then the winner if the series has reached w. So after each game the three facts are right, and both players of the game are counted. There are always at least two people for the next game, because n ≥ 2 and everybody who leaves joins the line.",
    complexity="O(n + m) with a deque. Direct with a list and `pop(0)`: the same answers with up to n moves per game. For 20 colleagues you will not notice, for 100,000 people and 200,000 games it is 2 · 10^10 moves in the worst case.",
    failure="Letting the series continue when a different person wins. The rule speaks about wins of one person in a row.",
    transfer_q="m can now be 10^15 with at most 6 people. The states must repeat at some point. What belongs to such a state?",
)


def gen_codes(rng, i):
    n = rng.randint(1, 9)
    rows = []
    for _ in range(n):
        k = rng.randint(1, 2)
        rows.append("".join(rng.choice("ab") for _ in range(2 * k)))
    return f"{n}\n" + "\n".join(rows) + "\n"


def _many_codes():
    import random
    rng = random.Random(3)
    rows = ["".join(rng.choice("abc") for _ in range(6)) for _ in range(2500)]
    return f"2500\n" + "\n".join(rows) + "\n"


exercise(
    id="B03-E18", slot="checkpoint", title="Torn tickets", family="swapped-halves-pairs", skill="pair-lookup", level=1150, minutes=20,
    statement="""
    Each of `n` tickets carries a code with an even number of letters. In a game, two **different** tickets belong together if the following works: tear one of them in the middle, swap its two halves, and you can read exactly the code of the other ticket. For example `abcd` and `cdab` belong together.

    Several tickets may carry the same code, and they are still different tickets. How many pairs of tickets belong together? The order within a pair does not matter.
    """,
    input="First line: `n`. Then `n` lines with one code each.", output="The number of pairs.",
    constraints="1 ≤ n ≤ 100,000, each code has 2 to 10 lowercase letters, an even number",
    samples=["5\nabcd\ncdab\nxyxy\nabcd\nxyxy\n"],
    tests=["1\naa\n", "2\naa\naa\n", "2\nab\nab\n", "3\nab\nba\nab\n", "4\nabab\nabab\nabab\nab\n", "3\nabcdef\ndefabc\nfedcba\n", "2\nabba\nbaab\n", _many_codes()],
    gen=gen_codes, n=13,
    solution=r"""
    n = int(input())
    earlier = {}
    pairs = 0
    for _ in range(n):
        code = input().strip()
        half = len(code) // 2
        swapped = code[half:] + code[:half]
        pairs += earlier.get(swapped, 0)
        earlier[code] = earlier.get(code, 0) + 1
    print(pairs)
    """,
    oracle=r"""
    n = int(input())
    codes = [input().strip() for _ in range(n)]
    pairs = 0
    for j in range(n):
        y = codes[j]
        h = len(y) // 2
        left, right = y[:h], y[h:]
        for x in codes[:j]:
            if len(x) == len(y) and x.startswith(right) and x.endswith(left):
                pairs += 1
    print(pairs)
    """,
    wrong=[("also pairs a ticket with itself", r"""
    n = int(input())
    c = {}
    for _ in range(n):
        s = input().strip()
        c[s] = c.get(s, 0) + 1
    total = 0
    for s, k in c.items():
        h = len(s) // 2
        total += k * c.get(s[h:] + s[:h], 0)
    print(total // 2)
    """), ("keeps the codes in a set and loses equal tickets", r"""
    n = int(input())
    seen = set()
    pairs = 0
    for _ in range(n):
        s = input().strip()
        h = len(s) // 2
        if s[h:] + s[:h] in seen:
            pairs += 1
        seen.add(s)
    print(pairs)
    """), ("reads the code backwards instead of swapping the halves", r"""
    n = int(input())
    c = {}
    pairs = 0
    for _ in range(n):
        s = input().strip()
        pairs += c.get(s[::-1], 0)
        c[s] = c.get(s, 0) + 1
    print(pairs)
    """)],
    hints=[
        "You hold one ticket in your hand. Exactly which code must another ticket carry to belong to it?",
        "Tickets xyxy and xyxy: swapping the halves gives the same code again, so these two belong together. But a single xyxy has no partner.",
        "Swapping twice gives the original code. So it does not matter which of the two tickets is torn.",
        "A map from code to the number of tickets with this code seen so far. A set would forget how many there are.",
        "Go through the tickets. For each, build the swapped code and add the number of earlier tickets that carry it. Then count this ticket.",
        "The swapped code is `code[half:] + code[:half]`. Ask for it before you count the current ticket. What happens with `xyxy` otherwise?",
    ],
    proof="Swapping the halves is its own inverse, so ticket i matches ticket j exactly when code i equals the swapped code j. For each j the program adds the number of earlier tickets with that code. So each matching pair i < j is counted once, at j. The current ticket is added only afterwards and never pairs with itself, and equal codes are counted by number.",
    complexity="O(n · L) on average for codes of length L. Direct: compare all pairs, n²/2 comparisons. For 1,000 tickets that is half a million and fine, for 100,000 it is five billion. The answer can reach about 5 · 10^9 and needs 64 bits.",
    failure="Counting all codes first and multiplying. Codes with equal halves then also match themselves and need a correction.",
    transfer_q="Codes can now have any length, and a ticket may be torn at *any* place. Which single code could represent all versions of a ticket?",
)


def gen_bracelets(rng, i):
    n = rng.randint(1, 8)
    k = rng.randint(1, 4)
    return f"{n}\n" + "".join("".join(rng.choice("rgb"[: 2 + i % 2]) for _ in range(k if rng.random() < .8 else k + 1)) + "\n" for _ in range(n))


exercise(
    id="B03-E19", slot="transfer", title="Bracelets in the shop window", family="bracelet-rotations", skill="set-membership", level=1130, minutes=22,
    statement="""
    A shop sells closed bracelets of coloured beads. The colours of each bracelet were written down as a word, starting at **some** bead and reading clockwise until all beads were named. A bracelet has no first bead, so `rgb`, `gbr` and `brg` can describe the same kind of bracelet.

    The clasp has a front side. Turning a bracelet over is therefore not allowed, and `rgb` and `bgr` are different kinds. How many different kinds of bracelets were written down?
    """,
    input="First line: `n`. Then `n` words of lowercase letters.", output="The number of different kinds.",
    constraints="1 ≤ n ≤ 20,000, each word has 1 to 12 letters",
    samples=["5\nrgb\nbrg\nbgr\nrg\ngr\n"],
    tests=["1\na\n", "3\na\naa\naaa\n", "4\naabb\nabba\nbbaa\nabab\n", "2\nabcabd\nabdabc\n", "3\nabc\nacb\nbac\n", "4\nabab\nbaba\nab\nba\n", "3\naab\naba\nabb\n"],
    gen=gen_bracelets, n=13,
    solution=r"""
    n = int(input())
    kinds = set()
    for _ in range(n):
        word = input().strip()
        turns = [word[i:] + word[:i] for i in range(len(word))]
        kinds.add(min(turns))
    print(len(kinds))
    """,
    oracle=r"""
    n = int(input())
    found = []
    for _ in range(n):
        word = input().strip()
        for old in found:
            if len(old) == len(word) and word in old + old:
                break
        else:
            found.append(word)
    print(len(found))
    """,
    wrong=[("treats words with the same beads as equal", r"""
    n = int(input())
    print(len({"".join(sorted(input().strip())) for _ in range(n)}))
    """), ("also allows turning the bracelet over", r"""
    n = int(input())
    kinds = set()
    for _ in range(n):
        w = input().strip()
        turns = [w[i:] + w[:i] for i in range(len(w))]
        turns += [t[::-1] for t in turns]
        kinds.add(min(turns))
    print(len(kinds))
    """), ("compares the words as they were written", r"""
    n = int(input())
    print(len({input().strip() for _ in range(n)}))
    """)],
    hints=[
        "Two words describe the same kind if one can be turned into the other. How many words can describe one bracelet with four beads?",
        "`rgb`, `gbr`, `brg` are one kind. `rg` and `gr` are one kind. `bgr` is a kind of its own, because reading backwards is not allowed.",
        "If every kind has one fixed representative word, then two bracelets are of the same kind exactly when their representatives are equal.",
        "A set of representatives counts the different kinds. No pairwise comparison is needed.",
        "For each word list all its turned versions and choose the one that comes first in the alphabet. Put it into the set. At the end print the size of the set.",
        "The version that starts at bead i is `word[i:] + word[:i]`. Which built-in function picks the first in the alphabet?",
    ],
    proof="Words of the same kind have the same list of turned versions, only in another order, so they have the same smallest version. Words of different kinds share no version, so their smallest versions differ. So the map from kind to smallest version is one-to-one, and the number of different values in the set is the number of kinds.",
    complexity="O(n · L²) for words of length L: about 144 letters handled per word at most. Direct: compare each word with every kind found so far, up to n²/2 comparisons. For 200 bracelets that is fine, for 20,000 different ones it is 200 million text searches.",
    failure="Sorting the beads. `abab` and `aabb` contain the same beads but are different bracelets.",
    transfer_q="The bracelet may now be turned over as well. Which versions must you add before choosing the smallest one?",
)


def _clock(x):
    return f"{x // 60:02d}:{x % 60:02d}"


def gen_shifts(rng, i):
    n = rng.randint(1, 7)
    points = [rng.randrange(1440) for _ in range(4)] + [0, 1439, 720]
    rows = []
    for _ in range(n):
        s, t = rng.sample(points, 2) if len(set(points)) > 1 else (0, 1)
        while s == t:
            t = rng.randrange(1440)
        rows.append(f"{_clock(s)} {_clock(t)}\n")
    return f"{n}\n" + "".join(rows)


exercise(
    id="B03-E20", slot="transfer", title="The busiest minute", family="overnight-shifts", skill="difference-array", level=1140, minutes=22,
    statement="""
    A hospital has `n` shifts that repeat every day. A shift from 08:00 to 16:30 is on duty from the minute 08:00 up to and including the minute 16:29. If the end is earlier than the start, the shift runs past midnight: from 22:00 to 06:00 means the late evening and the early morning.

    Find the first minute of the day, starting at 00:00, in which the most shifts are on duty at once, and print how many there are.
    """,
    input="First line: `n`. Then `n` lines with start and end as `HH:MM`. Start and end of a shift are never equal.", output="The minute as `HH:MM` and the number of shifts.",
    constraints="1 ≤ n ≤ 200,000, times from 00:00 to 23:59",
    samples=["3\n22:00 06:00\n05:30 14:00\n13:00 21:00\n"],
    tests=["1\n00:00 23:59\n", "1\n23:59 00:00\n", "1\n12:00 11:59\n", "2\n08:00 12:00\n12:00 16:00\n", "2\n23:00 01:00\n00:30 02:00\n", "3\n20:00 00:00\n00:00 04:00\n19:00 23:00\n", "2\n23:00 00:01\n23:30 00:02\n", "2\n10:00 09:00\n09:00 10:00\n"],
    gen=gen_shifts, n=13,
    solution=r"""
    DAY = 24 * 60

    def minute(text):
        hours, minutes = text.split(":")
        return int(hours) * 60 + int(minutes)

    change = [0] * (DAY + 1)
    for _ in range(int(input())):
        start, end = map(minute, input().split())
        change[start] += 1
        change[end] -= 1
        if end < start:
            change[0] += 1

    on_duty = 0
    most = -1
    when = 0
    for m in range(DAY):
        on_duty += change[m]
        if on_duty > most:
            most = on_duty
            when = m
    print(f"{when // 60:02d}:{when % 60:02d}", most)
    """,
    oracle=r"""
    n = int(input())
    shifts = []
    for _ in range(n):
        a, b = input().split()
        s = int(a[:2]) * 60 + int(a[3:])
        e = int(b[:2]) * 60 + int(b[3:])
        shifts.append((s, (e - s) % 1440))
    best = max(range(1440), key=lambda m: (sum((m - s) % 1440 < length for s, length in shifts), -m))
    print("%02d:%02d" % divmod(best, 60), sum((best - s) % 1440 < length for s, length in shifts))
    """,
    wrong=[("does not carry night shifts into the morning", r"""
    def f(x):
        return int(x[:2]) * 60 + int(x[3:])
    c = [0] * 1441
    for _ in range(int(input())):
        a, b = input().split()
        s, e = f(a), f(b)
        c[s] += 1
        if e > s:
            c[e] -= 1
    t, best, when = 0, -1, 0
    for m in range(1440):
        t += c[m]
        if t > best:
            best, when = t, m
    print("%02d:%02d" % divmod(when, 60), best)
    """), ("counts the end minute as on duty", r"""
    def f(x):
        return int(x[:2]) * 60 + int(x[3:])
    c = [0] * 1442
    for _ in range(int(input())):
        a, b = input().split()
        s, e = f(a), f(b)
        c[s] += 1
        c[e + 1] -= 1
        if e < s:
            c[0] += 1
    t, best, when = 0, -1, 0
    for m in range(1440):
        t += c[m]
        if t > best:
            best, when = t, m
    print("%02d:%02d" % divmod(when, 60), best)
    """), ("exchanges start and end of a night shift", r"""
    def f(x):
        return int(x[:2]) * 60 + int(x[3:])
    c = [0] * 1441
    for _ in range(int(input())):
        a, b = input().split()
        s, e = sorted((f(a), f(b)))
        c[s] += 1
        c[e] -= 1
    t, best, when = 0, -1, 0
    for m in range(1440):
        t += c[m]
        if t > best:
            best, when = t, m
    print("%02d:%02d" % divmod(when, 60), best)
    """)],
    hints=[
        "A day has 1440 minutes. How would you describe a night shift using only minutes of one day, from 0 to 1439?",
        "22:00 to 06:00 covers the minutes 0 to 359 and 1320 to 1439. It is on duty when the day starts and when the day ends.",
        "The number on duty changes only at the start and at the end of a shift. At minute 0 you must know how many are already on duty.",
        "A list with one place per minute of the day. The number of shifts may be large, the day stays small.",
        "Turn the times into minutes. For each shift note +1 at the start and −1 at the end. If it crosses midnight, note one more +1 at minute 0. Then walk through the day with a running number.",
        "The end minute itself is off duty, so the −1 goes exactly there. The additional line for a night shift is `change[0] += 1`.",
    ],
    proof="A shift with start < end is on duty for the minutes start…end − 1, and +1 at start with −1 at end gives exactly that. A night shift is on duty from 0 to end − 1 and from start to 1439. The +1 at 0, the −1 at end and the +1 at start give the value 1 in exactly these minutes. The sum over all shifts is the number on duty. The walk keeps the first minute with the largest value.",
    complexity="O(n + 1440) time and 1441 counters. Direct: check every shift for every minute, 1440·n steps. For 50 shifts that is 72,000 and fine, for 200,000 it is 288 million, which is slow in Python and acceptable in C++.",
    failure="Forgetting those already on duty at midnight. Then the running number is too small all morning and can even become negative.",
    transfer_q="Shifts now repeat every week and can last several days. What is the length of the list, and what must you note at minute 0?",
)


def gen_fence(rng, i):
    top = 9 if i < 10 else 10**8
    k = rng.randint(1, 4)
    xs = sorted(rng.sample(range(0, top + 1), k + 1))
    if k == 1:
        points = [(xs[0], 0), (xs[1], 0), (rng.randint(0, top), rng.randint(1, top))]
    else:
        points = [(xs[0], 0)] + [(x, rng.randint(1, top)) for x in xs[1:-1]] + [(xs[-1], 0)]
    dx, dy = rng.randint(-top, top), rng.randint(-top, top)
    if rng.random() < .5:
        points = [(y, x) for x, y in points]
    turn = rng.randrange(len(points))
    points = points[turn:] + points[:turn]
    return f"{len(points)}\n" + "".join(f"{x + dx} {y + dy}\n" for x, y in points)


exercise(
    id="B03-E21", slot="transfer", title="Posts along the fence", family="lattice-fence-posts", skill="gcd-divisibility", level=1150, minutes=22,
    statement="""
    A field is a polygon. Its corners have whole-number coordinates in metres and are given in order along the fence. The fence runs straight from each corner to the next and from the last corner back to the first. It never touches or crosses itself.

    The farmer puts a post at every point **on the fence** whose two coordinates are both whole numbers. That includes all corners. How many posts are needed?
    """,
    input="First line: `n`, the number of corners. Then `n` lines with `x` and `y`.", output="The number of posts.",
    constraints="3 ≤ n ≤ 100,000, −10^9 ≤ x, y ≤ 10^9",
    samples=["3\n0 0\n6 0\n0 4\n"],
    tests=["3\n0 0\n1 0\n0 1\n", "4\n0 0\n5 0\n5 5\n0 5\n", "4\n-3 -3\n3 -3\n3 3\n-3 3\n", "3\n0 0\n2 1\n1 2\n", "4\n0 0\n4 2\n8 0\n4 9\n", "3\n-1000000000 -1000000000\n1000000000 -1000000000\n1000000000 1000000000\n",
           "5\n0 0\n10 0\n10 6\n5 3\n0 6\n"],
    gen=gen_fence, n=13,
    solution=r"""
    from math import gcd

    n = int(input())
    corners = [tuple(map(int, input().split())) for _ in range(n)]
    posts = 0
    for i in range(n):
        x1, y1 = corners[i - 1]
        x2, y2 = corners[i]
        posts += gcd(abs(x2 - x1), abs(y2 - y1))
    print(posts)
    """,
    oracle=r"""
    from fractions import Fraction
    n = int(input())
    c = [tuple(map(int, input().split())) for _ in range(n)]
    total = 0
    points = set()
    small = all(abs(v) <= 200 for p in c for v in p)
    for (x1, y1), (x2, y2) in zip(c, c[1:] + c[:1]):
        dx, dy = x2 - x1, y2 - y1
        if small:
            for x in range(min(x1, x2), max(x1, x2) + 1):
                for y in range(min(y1, y2), max(y1, y2) + 1):
                    if (x - x1) * dy == (y - y1) * dx:
                        points.add((x, y))
        elif dx == 0:
            total += abs(dy)
        else:
            # whole y values appear once every `denominator` columns
            total += abs(dx) // Fraction(dy, dx).denominator
    print(len(points) if small else total)
    """,
    wrong=[("counts every corner twice", r"""
    from math import gcd
    n = int(input())
    c = [tuple(map(int, input().split())) for _ in range(n)]
    print(sum(gcd(abs(a[0] - b[0]), abs(a[1] - b[1])) + 1 for a, b in zip(c, c[1:] + c[:1])))
    """), ("forgets the last side back to the first corner", r"""
    from math import gcd
    n = int(input())
    c = [tuple(map(int, input().split())) for _ in range(n)]
    print(sum(gcd(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(c, c[1:])))
    """), ("counts the longer of the two coordinate differences", r"""
    n = int(input())
    c = [tuple(map(int, input().split())) for _ in range(n)]
    print(sum(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(c, c[1:] + c[:1])))
    """)],
    hints=[
        "Look at one straight piece first. How many posts stand on the way from (0, 0) to (6, 4)?",
        "From (0, 0) to (6, 4): the posts are at (0, 0), (3, 2) and (6, 4). Why is there no post at x = 1 or x = 2?",
        "Posts on one side are equally spaced. If there are k steps, k must divide both the difference in x and the difference in y.",
        "No list of points is needed, only one number per side. A set of all points would be far too large for long sides.",
        "For each side compute both differences. The largest number that divides both is the number of steps. If each side counts only one of its two corners, the sum over all sides is the answer.",
        "In Python, `corners[i - 1]` for i = 0 is the last corner, so the closing side is included. What does your function return if one of the differences is 0?",
    ],
    proof="Let g be the gcd of the differences dx and dy of a side. The points (x1 + j·dx/g, y1 + j·dy/g) for j = 0…g are whole. There are no others: dx/g and dy/g have no common divisor, so a whole point must advance by a multiple of this step. So the side has g + 1 posts, or g if we leave out its first corner. Each corner is the first corner of exactly one side, and sides meet only at corners, so the sum of all g counts each post once.",
    complexity="O(n log V) time for coordinate differences up to V. Direct: test every whole x along each side, up to 2·10^9 steps for a single long side. For a garden with sides of 50 metres that is perfectly fine. Differences reach 2·10^9 and the sum 2·10^14, so use 64 bits.",
    failure="Adding g + 1 for each side. Every corner then belongs to two sides and is counted twice.",
    transfer_q="How many whole points lie on both of two crossing sides? Can it be more than one, and when is it none although the lines cross?",
)


def gen_wall(rng, i):
    n, m = rng.randint(1, 9), rng.randint(0, 6)
    rows = []
    for _ in range(m):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)}\n")
    return f"{n} {m}\n" + "".join(rows)


def _wide_wall():
    import random
    rng = random.Random(14)
    n, m = 3000, 900
    rows = []
    for _ in range(m):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)}\n")
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B03-E22", slot="reserve", title="The wall of lights", family="range-toggle-blocks", skill="difference-array", level=1100, minutes=18,
    statement="""
    A wall has `n` lamps in a row, numbered 1 to `n`. All are off. An artist presses `m` switches one after another. Switch `l r` changes every lamp from number `l` to number `r`, both included: lamps that are off go on, and lamps that are on go off.

    After all switches, print how many lamps are on, and the length of the longest stretch of neighbouring lamps that are all on.
    """,
    input="First line: `n` and `m`. Then `m` lines with `l` and `r`.", output="Two integers: the number of lamps that are on and the length of the longest lit stretch.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ m ≤ 200,000, 1 ≤ l ≤ r ≤ n",
    samples=["8 3\n2 6\n4 5\n8 8\n"],
    tests=["1 0\n", "1 1\n1 1\n", "5 2\n1 5\n1 5\n", "5 1\n1 5\n", "6 2\n1 3\n4 6\n", "7 2\n1 4\n4 7\n", "4 3\n1 4\n2 2\n2 2\n", _wide_wall()],
    gen=gen_wall, n=13,
    solution=r"""
    n, m = map(int, input().split())
    change = [0] * (n + 2)
    for _ in range(m):
        l, r = map(int, input().split())
        change[l] += 1
        change[r + 1] -= 1

    presses = 0
    lit = 0
    stretch = 0
    longest = 0
    for lamp in range(1, n + 1):
        presses += change[lamp]
        if presses % 2 == 1:
            lit += 1
            stretch += 1
            longest = max(longest, stretch)
        else:
            stretch = 0
    print(lit, longest)
    """,
    oracle=r"""
    n, m = map(int, input().split())
    wall = ["."] * n
    for _ in range(m):
        l, r = map(int, input().split())
        wall[l - 1:r] = ["." if x == "#" else "#" for x in wall[l - 1:r]]
    picture = "".join(wall)
    print(picture.count("#"), max(map(len, picture.split("."))))
    """,
    wrong=[("only ever switches lamps on", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 2)
    for _ in range(m):
        l, r = map(int, input().split())
        c[l] += 1
        c[r + 1] -= 1
    p = lit = s = best = 0
    for i in range(1, n + 1):
        p += c[i]
        if p > 0:
            lit += 1
            s += 1
            best = max(best, s)
        else:
            s = 0
    print(lit, best)
    """), ("leaves the last lamp of each range unchanged", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 2)
    for _ in range(m):
        l, r = map(int, input().split())
        c[l] += 1
        c[r] -= 1
    p = lit = s = best = 0
    for i in range(1, n + 1):
        p += c[i]
        if p % 2:
            lit += 1
            s += 1
            best = max(best, s)
        else:
            s = 0
    print(lit, best)
    """), ("never starts a new stretch", r"""
    n, m = map(int, input().split())
    c = [0] * (n + 2)
    for _ in range(m):
        l, r = map(int, input().split())
        c[l] += 1
        c[r + 1] -= 1
    p = lit = 0
    for i in range(1, n + 1):
        p += c[i]
        lit += p % 2
    print(lit, lit)
    """)],
    hints=[
        "What do you need to know about a single lamp at the end: every single switch, or only something about their number?",
        "Switches 2–6 and 4–5: lamps 4 and 5 were changed twice and are off. Lamps 2, 3 and 6 were changed once and are on.",
        "A lamp is on exactly when the number of switches that contain it is odd.",
        "A list of changes at the borders of the ranges. The number of switches for a lamp is the sum of all changes up to it.",
        "For each switch note +1 at l and −1 at r + 1. Walk along the wall with the running number. If it is odd, the lamp is on and the current stretch grows. Otherwise the stretch ends.",
        "Two counters in the walk: `lit` only grows, `stretch` goes back to 0 at a dark lamp. When do you compare with `longest`?",
    ],
    proof="Each switch that contains a lamp turns it over, so starting from off it is on exactly after an odd number of them. The running number after lamp i is the number of ranges with l ≤ i ≤ r, because each range adds 1 from l on and removes it from r + 1 on. The walk therefore knows the state of each lamp. It counts lit lamps and keeps the largest length of a run without a dark lamp.",
    complexity="O(n + m) time, O(n) memory. Direct: change every lamp of every range, up to n·m = 4·10^10 steps. For 100 lamps and 50 switches that is at most 5,000 and the direct loop is the simplest solution.",
    failure="Treating a switch as “on”. Two switches over the same lamp cancel each other.",
    transfer_q="Each lamp now has three states: off, dim and bright, and a switch moves it to the next one in a circle. What do you test instead of odd or even?",
)


def gen_marks(rng, i):
    n = rng.randint(1, 9)
    return f"{n} {rng.randint(1, 6)}\n{' '.join(str(rng.randint(0, 20)) for _ in range(n))}\n"


def _many_marks():
    import random
    rng = random.Random(6)
    return f"900 5000\n{' '.join(str(rng.randint(0, 10**6)) for _ in range(900))}\n"


exercise(
    id="B03-E23", slot="reserve", title="Tape over the scratches", family="tape-over-marks", skill="greedy-choice", level=1050, minutes=16,
    statement="""
    A long table edge has scratches at `n` points. You cover them with strips of tape. Each strip is exactly `L` millimetres long and cannot be cut. A strip that starts at position p covers everything from p to p + L, including both ends. Strips may overlap and may stick out past the outermost scratches.

    What is the smallest number of strips that covers all scratches?
    """,
    input="First line: `n` and `L`. Second line: the positions of the scratches in millimetres, in no particular order.", output="The smallest number of strips.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ L ≤ 10^9, 0 ≤ position ≤ 10^9. Positions may repeat.",
    samples=["6 3\n10 1 4 2 5 11\n"],
    tests=["1 1\n0\n", "3 5\n7 7 7\n", "2 5\n0 5\n", "2 5\n0 6\n", "4 2\n9 6 3 0\n", "5 3\n2 3 4 5 6\n", "4 1000000000\n0 1000000000 5 999999999\n", _many_marks()],
    gen=gen_marks, n=13,
    solution=r"""
    n, length = map(int, input().split())
    scratches = sorted(map(int, input().split()))
    strips = 0
    covered_to = -1
    for position in scratches:
        if position > covered_to:
            strips += 1
            covered_to = position + length
    print(strips)
    """,
    oracle=r"""
    n, L = map(int, input().split())
    x = sorted(set(map(int, input().split())))
    # best[i] = fewest strips for the first i scratches; the last strip covers scratches j+1..i
    best = [0] + [None] * len(x)
    for i in range(1, len(x) + 1):
        options = []
        j = i - 1
        while j >= 0 and x[i - 1] - x[j] <= L:
            options.append(best[j] + 1)
            j -= 1
        best[i] = min(options)
    print(best[len(x)])
    """,
    wrong=[("divides the table into fixed sections", r"""
    n, L = map(int, input().split())
    print(len({int(p) // L for p in input().split()}))
    """), ("does not count a scratch exactly at the end of a strip as covered", r"""
    n, L = map(int, input().split())
    strips = 0
    end = 0
    for p in sorted(map(int, input().split())):
        if p >= end:
            strips += 1
            end = p + L
    print(strips)
    """), ("works through the scratches in the given order", r"""
    n, L = map(int, input().split())
    strips = 0
    end = -1
    for p in map(int, input().split()):
        if p > end:
            strips += 1
            end = p + L
    print(strips)
    """)],
    hints=[
        "Which scratch must be covered by some strip, and where can you place that strip so that it helps the most?",
        "Scratches 1 2 4 5 10 11 and L = 3. A strip from 1 to 4 covers three of them. The next must cover 5 and reaches 8. The third covers 10 and 11.",
        "Look at the leftmost scratch that is not covered yet. A strip that covers it reaches furthest to the right if it starts exactly there.",
        "A sorted list and one number: how far the last strip reaches.",
        "Sort the positions. For each scratch: if it lies beyond the end of the last strip, start a new strip there. Otherwise it is already covered.",
        "The condition for a new strip is `position > covered_to`. With `>=` a scratch exactly at the end would get an unnecessary strip.",
    ],
    proof="The leftmost uncovered scratch x must be covered by some strip, which starts at x or further left and so reaches at most x + L. Moving it to start at x loses no scratch, because none is uncovered to the left of x, and it may gain some on the right. So some best solution starts a strip at x. The remaining uncovered scratches form a smaller task of the same kind, and the argument repeats.",
    complexity="O(n log n) time for sorting. Direct: try all ways to divide the sorted scratches into groups, 2^(n−1) of them, good for testing up to about 18 scratches. Any larger case needs the argument.",
    failure="Using a fixed grid of sections. Scratches at 2 and 4 lie in different sections for L = 3, although one strip covers both.",
    transfer_q="You have strips of two lengths, and long ones cost more. Does starting at the leftmost scratch still help, and what is no longer clear?",
)


def gen_refunds(rng, i):
    n = rng.randint(1, 12)
    return f"{n}\n{' '.join(str(rng.randint(1, 3) * rng.choice((1, 1, -1))) for _ in range(n))}\n"


def _many_refunds():
    import random
    rng = random.Random(41)
    return f"2500\n{' '.join(str(rng.randint(1, 60) * rng.choice((1, -1))) for _ in range(2500))}\n"


exercise(
    id="B03-E24", slot="reserve", title="Where did this refund come from", family="refund-latest-purchase", skill="pair-lookup", level=1180, minutes=24,
    statement="""
    A shop keeps a list of card payments. A positive number is a purchase of that amount, a negative number is a refund. A refund of −30 always cancels a purchase of exactly 30 that comes **earlier** in the list and has not been cancelled yet. If there are several, it cancels the most recent of them. If there is none, the refund is suspicious.

    The age of a refund is the number of places between it and its purchase: a refund directly after its purchase has age 1. Print the sum of the ages of all refunds that have a purchase, and the number of suspicious refunds.
    """,
    input="First line: `n`. Second line: `n` integers different from 0, in order of time.", output="Two integers: the sum of the ages and the number of suspicious refunds.",
    constraints="1 ≤ n ≤ 200,000, −10^9 ≤ amount ≤ 10^9, no amount is 0",
    samples=["7\n30 20 30 -30 -20 -30 -30\n"],
    tests=["1\n5\n", "1\n-5\n", "2\n-5 5\n", "4\n5 5 -5 -5\n", "3\n7 7 -7\n", "5\n1 -1 -1 1 -1\n", "4\n1000000000 -999999999 3 -1000000000\n", _many_refunds()],
    gen=gen_refunds, n=13,
    solution=r"""
    n = int(input())
    open_places = {}
    ages = 0
    suspicious = 0
    for place, amount in enumerate(map(int, input().split())):
        if amount > 0:
            open_places.setdefault(amount, []).append(place)
        else:
            waiting = open_places.get(-amount)
            if waiting:
                ages += place - waiting.pop()
            else:
                suspicious += 1
    print(ages, suspicious)
    """,
    oracle=r"""
    n = int(input())
    pay = list(map(int, input().split()))
    cancelled = [False] * n
    ages = bad = 0
    for j in range(n):
        if pay[j] < 0:
            i = j - 1
            while i >= 0 and (cancelled[i] or pay[i] != -pay[j]):
                i -= 1
            if i < 0:
                bad += 1
            else:
                cancelled[i] = True
                ages += j - i
    print(ages, bad)
    """,
    wrong=[("cancels the oldest purchase of that amount", r"""
    n = int(input())
    d = {}
    ages = bad = 0
    for i, x in enumerate(map(int, input().split())):
        if x > 0:
            d.setdefault(x, []).append(i)
        elif d.get(-x):
            ages += i - d[-x].pop(0)
        else:
            bad += 1
    print(ages, bad)
    """), ("remembers only the latest purchase of each amount", r"""
    n = int(input())
    d = {}
    ages = bad = 0
    for i, x in enumerate(map(int, input().split())):
        if x > 0:
            d[x] = i
        elif -x in d:
            ages += i - d.pop(-x)
        else:
            bad += 1
    print(ages, bad)
    """), ("uses the same purchase for several refunds", r"""
    n = int(input())
    d = {}
    ages = bad = 0
    for i, x in enumerate(map(int, input().split())):
        if x > 0:
            d[x] = i
        elif -x in d:
            ages += i - d[-x]
        else:
            bad += 1
    print(ages, bad)
    """)],
    hints=[
        "When a refund of −30 arrives, which entries of the list are candidates? Which of them do you want?",
        "30 20 30 −30 −20 −30 −30. The first refund cancels the third entry, age 1. The refund of 20 has age 3. The next −30 goes back to the very first entry, age 5. The last one is suspicious. Result: 9 and 1.",
        "For each amount, only the purchases that are still open matter. They are used from the newest to the oldest.",
        "A map from amount to its own pile of open places. A single number per amount is not enough, because an older purchase becomes important again later.",
        "On a purchase, put its place on the pile of its amount. On a refund, look at the pile of the positive amount. If it is empty, the refund is suspicious. Otherwise take the top place and add the difference.",
        "`open_places.setdefault(amount, []).append(place)` creates the pile when needed. For a refund the key is `-amount`.",
    ],
    proof="For each amount the pile contains exactly the places of its open purchases, in order of time. A purchase is added on top. A refund takes the top, which is the most recent open purchase, as the rule demands, and it is then no longer open. Different amounts never influence each other. So every refund finds the right purchase, or the pile is empty and none exists.",
    complexity="O(n) on average, because each purchase enters and leaves a pile at most once. Direct: search backwards from each refund, up to n²/2 steps. For a day with 500 payments that is fine, for 200,000 payments it can be 2 · 10^10. The sum of ages can reach about 10^10 and needs 64 bits.",
    failure="Storing one place per amount. Two purchases of 30 followed by two refunds then produce a false alarm.",
    transfer_q="A refund may now also cancel a purchase that is up to 1 larger than the refund. Which part of the lookup still works, and what must you decide first?",
)

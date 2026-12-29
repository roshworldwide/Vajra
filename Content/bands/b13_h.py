from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e13(rng, i):
    n = rng.randint(3, 7) if i < 12 else 7
    h = list(range(n))
    rng.shuffle(h)
    stack, seen = [], []
    for x in h:
        while stack and stack[-1] < x:
            stack.pop()
        stack.append(x)
        seen.append(len(stack))
    lose = [0.2, 0.5, 0.7][i % 3]
    seen = [0 if rng.random() < lose else x for x in seen]
    if i % 5 == 4:
        seen[rng.randrange(n)] = rng.randint(1, n)
    return f"{n}\n{' '.join(map(str, seen))}\n"


E13 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, seen = data[0], data[1:]
    least = 1
    count = [0] * n
    for i in range(n - 1, -1, -1):          # the smallest number that can still reach the later notes
        least = max(least - 1, 1)
        if seen[i]:
            if seen[i] < least:
                print(-1)
                return
            least = seen[i]
        count[i] = least
    if count[0] != 1:
        print(-1)
        return
    height = [0] * n
    stack, given = [], 0
    for i in range(n):
        while len(stack) >= count[i]:       # hidden by the new tower
            given += 1
            height[stack.pop()] = given
        stack.append(i)
    while stack:
        given += 1
        height[stack.pop()] = given
    print(*height)

main()
"""

exercise(
    id="B13-E13", slot="checkpoint", title="The skyline log with missing pages", family="b13-visible-counts", skill="reverse-construction", level=3000, minutes=75,
    statement="""
    A city grew from west to east. In year `i` tower `i` was built directly east of all earlier ones. The towers have the heights 1 to `n`, each height exactly once. Every year, after the building work, a painter stood far in the east, looked west, and noted how many towers were visible. A tower is visible if no tower further east is higher.

    Some notes have been lost. Find heights that agree with all remaining notes. If there are several possibilities, give the one that is smallest when the towers are compared from west to east: tower 1 as low as possible, then tower 2, and so on.
    """,
    input="First line `n`. Second line `c_1 … c_n`: the number of visible towers noted in year `i`, or `0` if the note is lost.",
    output="One line with the heights of towers 1 to `n`, or `-1` if no heights agree with the notes.",
    constraints="1 ≤ n ≤ 5·10^5, 0 ≤ c_i ≤ n",
    samples=["5\n1 0 0 3 0\n", "3\n1 1 3\n"],
    tests=["1\n0\n", "1\n1\n", "4\n0 0 0 0\n", "4\n1 2 3 4\n", "5\n1 2 1 2 1\n", "3\n2 0 0\n", "6\n0 2 0 0 4 0\n", "6\n1 2 3 2 3 1\n", "5\n0 0 3 0 0\n", "7\n0 0 0 0 0 3 0\n", "4\n0 0 0 4\n"],
    gen=gen_e13, n=13,
    solution=E13,
    oracle=r"""
    from itertools import permutations
    n = int(input())
    seen = list(map(int, input().split()))
    for h in permutations(range(1, n + 1)):
        for i in range(n):
            if seen[i] and seen[i] != sum(all(h[k] < h[j] for k in range(j + 1, i + 1)) for j in range(i + 1)):
                break
        else:
            print(*h)
            break
    else:
        print(-1)
    """,
    wrong=[("replaces a lost note by 1 whenever nothing is known", r"""
    n = int(input())
    seen = list(map(int, input().split()))
    seen = [x or 1 for x in seen]
    if seen[0] != 1 or any(b > a + 1 for a, b in zip(seen, seen[1:])):
        print(-1)
    else:
        height, stack, given = [0] * n, [], 0
        for i in range(n):
            while len(stack) >= seen[i]:
                given += 1
                height[stack.pop()] = given
            stack.append(i)
        while stack:
            given += 1
            height[stack.pop()] = given
        print(*height)
    """), ("replaces a lost note by the one before", r"""
    n = int(input())
    seen = list(map(int, input().split()))
    last = 1
    for i in range(n):
        seen[i] = last = seen[i] or last
    if seen[0] != 1 or any(b > a + 1 for a, b in zip(seen, seen[1:])):
        print(-1)
    else:
        height, stack, given = [0] * n, [], 0
        for i in range(n):
            while len(stack) >= seen[i]:
                given += 1
                height[stack.pop()] = given
            stack.append(i)
        while stack:
            given += 1
            height[stack.pop()] = given
        print(*height)
    """), ("gives the towers that stay visible the heights in the wrong direction", swap(E13, "    while stack:\n        given += 1\n        height[stack.pop()] = given", "    for x in stack:\n        given += 1\n        height[x] = given"))],
    hints=[
        "Keep the visible towers in a list from west to east. What does a new tower do to this list? What does the note tell you about it?",
        "Let the notes be 1 2 1. Tower 2 is lower than tower 1. Tower 3 hides both. Which heights are possible, and which is the smallest? Now lose the second note.",
        "If all notes are known, the list after each year is fixed: the new tower hides the last towers of the list until c_i − 1 of them are left. Towers disappear from the list in a fixed order. Compare this order with the heights.",
        "Giving height 1 to the first tower that disappears, 2 to the second, and so on, is the smallest solution for known notes. For lost notes: hiding a tower earlier can only make it lower.",
        "The number of visible towers grows by at most 1 per year. Go through the notes from right to left and keep the smallest number that can still reach all later notes. Fill the lost notes with it. A note below this number means −1.",
        "`least = max(least - 1, 1)`, then compare with the note if there is one. Then run a stack: `while len(stack) >= count[i]:` remove the last tower and give it the next height. At the end empty the stack in the same way.",
    ],
    proof="""
    **Known notes.** The visible towers form a stack with falling heights. Tower i removes all lower towers from the top and is placed on it, so after year i tower i is at depth c_i. Therefore c_1 = 1 and 1 ≤ c_i ≤ c_{i−1} + 1. If this holds, the notes fix the stack at all times. Let r(x) be the place of tower x in the order of removal, where the stack is emptied from the top after year n.

    *r is a solution.* A new tower i removes only towers with smaller r. The tower left below it is removed after i, so it is higher. So the notes come out right.

    *r is the smallest solution.* Let h be another solution that agrees with r for all towers before x. When x arrives, x − c_x towers have been removed, and they have the heights 1 … x − c_x. Let k be the number of towers that arrive after x and are removed before x. All of them are lower than x, since they stand between x and the first tower that hides x. So x is the highest of k + 1 towers whose heights are all above x − c_x, and h(x) ≥ x − c_x + k + 1 = r(x).

    **Which notes can be completed.** Going from year i to a later year j, the count grows by at most j − i. So c_i ≥ c_j − (j − i) is necessary. Let m_i be the greatest of 1 and all c_j − (j − i) for known c_j with j ≥ i. Every completion is at least m_i in each year. The program computes m_i from right to left, and rejects a known c_i < m_i and m_1 > 1. Otherwise m agrees with the notes, and m_i ≤ m_{i−1} + 1 by definition, so m is a completion.

    **m gives the smallest heights.** Let c be another completion and x the first year with m_x < c_x. For a tower y let t(y) be the year in which it is removed (n + 1 if it stays), that is the first year after y with a count ≤ the count of year y. Counting as above gives r(y) = t(y) − c_y. For all y < x the counts of year y agree, and m ≤ c everywhere, so under m the tower y is removed no later. So r_m(y) ≤ r_c(y) for all y < x. In year x, the completion m removes a tower that c keeps, because m_x < c_x. For this tower the inequality is strict. So the first difference between the two solutions is in favour of m.
    """,
    complexity="O(n) time and memory: every tower enters and leaves the stack once.",
    failure="Treating the smallest solution as an ordering task with a priority queue over all comparisons. It works for known notes, but it does not say how to fill the lost ones.",
    transfer_q="The painter now stands in the west and looks east. Which part of the notes is still informative, and how does the smallest solution change?",
)


def gen_e14(rng, i):
    k = [3, 4, 3, 5, 1000][i % 5] if i < 11 else [7, 1000000000][i % 2]
    small = k <= 4
    n = rng.randint(4, 12) if small else 300
    q = 8 if small else 60
    text = "".join(rng.choice("ab" if rng.random() < 0.6 else "aab" if i % 2 else "abb") for _ in range(n))
    rows = []
    for _ in range(q):
        part = []
        for _ in range(2):
            size = rng.randint(1, min(n, 5)) if small else rng.randint(1, 12)
            left = rng.randint(1, n - size + 1)
            part += [left, left + size - 1]
        rows.append(" ".join(map(str, part)) + "\n")
    return f"{n} {k} {q}\n{text}\n" + "".join(rows)


exercise(
    id="B13-E14", slot="checkpoint", title="Ribbons that can become each other", family="b13-ribbon-rewrites", skill="novel-invariants", level=3040, minutes=70,
    statement="""
    A ribbon is a row of beads of the kinds `a` and `b`. A number `k` is given. At any place of the ribbon, and as often as you like, you may do the following:

    - remove two neighbouring beads `aa`, or insert `aa`
    - remove `k` neighbouring beads `b`, or insert `k` beads `b` in one place
    - replace `ab` by `k − 1` beads `b` followed by one `a`, or do the reverse

    You are given a long ribbon and `q` questions. Each question names two pieces of it. Can a copy of the first piece be turned into a copy of the second?
    """,
    input="First line `n`, `k` and `q`. Second line the ribbon. Then `q` lines `l1 r1 l2 r2`: the pieces from bead `l1` to `r1` and from `l2` to `r2`, counted from 1.",
    output="For each question `YES` or `NO`.",
    constraints="1 ≤ n, q ≤ 2·10^5, 3 ≤ k ≤ 10^9, 1 ≤ l ≤ r ≤ n for both pieces",
    samples=["8 3 4\nabbabaab\n1 2 2 4\n1 1 3 3\n1 4 7 8\n5 7 8 8\n"],
    tests=["1 3 1\na\n1 1 1 1\n", "2 3 1\nab\n1 1 2 2\n", "7 3 3\nbbbabab\n1 3 4 7\n4 5 5 6\n1 1 2 3\n", "7 4 3\nabaabba\n1 3 2 2\n1 3 5 6\n3 5 6 6\n"],
    gen=gen_e14, n=13,
    solution=r"""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, k, q = map(int, data[:3])
        text = data[3]
        turn, step = [0] * (n + 1), [0] * (n + 1)
        x = y = 0
        for i, bead in enumerate(text, 1):
            if bead == "a":
                x ^= 1
            else:
                y = (y - 1 if x else y + 1) % k
            turn[i], step[i] = x, y

        def value(left, right):
            s = turn[left - 1]
            d = step[right] - step[left - 1]
            return s ^ turn[right], (-d if s else d) % k

        num = list(map(int, data[4:]))
        out = []
        for j in range(0, 4 * q, 4):
            out.append("YES" if value(num[j], num[j + 1]) == value(num[j + 2], num[j + 3]) else "NO")
        print("\n".join(out))

    main()
    """,
    oracle=r"""
    n, k, q = map(int, input().split())
    text = input().strip()
    if k <= 4:
        # join all short ribbons that are one step apart
        limit = 11
        group = {}

        def find(w):
            while group[w] != w:
                group[w] = group[group[w]]
                w = group[w]
            return w

        layer, words = [""], [""]
        for _ in range(limit):
            layer = [w + c for w in layer for c in "ab"]
            words += layer
        group = {w: w for w in words}
        rules = [("aa", ""), ("b" * k, ""), ("ab", "b" * (k - 1) + "a")]
        for w in words:
            for old, new in rules:
                at = w.find(old)
                while at >= 0:
                    v = w[:at] + new + w[at + len(old):]
                    if len(v) <= limit:
                        group[find(w)] = find(v)
                    at = w.find(old, at + 1)
        name = find
    else:
        # let the beads act on two marked corners of a polygon with k corners
        def name(w):
            here = []
            for corner in (0, 1):
                for c in reversed(w):
                    corner = -corner % k if c == "a" else (corner + 1) % k
                here.append(corner)
            return tuple(here)
    for _ in range(q):
        a, b, c, d = map(int, input().split())
        print("YES" if name(text[a - 1:b]) == name(text[c - 1:d]) else "NO")
    """,
    wrong=[("compares only the numbers of the beads", r"""
    n, k, q = map(int, input().split())
    text = input().strip()
    for _ in range(q):
        a, b, c, d = map(int, input().split())
        u, v = text[a - 1:b], text[c - 1:d]
        same = (u.count("a") - v.count("a")) % 2 == 0 and (u.count("b") - v.count("b")) % k == 0
        print("YES" if same else "NO")
    """), ("subtracts the values of the beginnings without a change of direction", r"""
    n, k, q = map(int, input().split())
    text = input().strip()
    turn, step = [0], [0]
    for bead in text:
        turn.append(turn[-1] ^ (bead == "a"))
        step.append(step[-1] if bead == "a" else step[-1] + (-1 if turn[-1] else 1))
    for _ in range(q):
        a, b, c, d = map(int, input().split())
        u = (turn[b] ^ turn[a - 1], (step[b] - step[a - 1]) % k)
        v = (turn[d] ^ turn[c - 1], (step[d] - step[c - 1]) % k)
        print("YES" if u == v else "NO")
    """), ("cancels only aa and blocks of k beads b", r"""
    n, k, q = map(int, input().split())
    text = input().strip()

    def reduce(w):
        old = None
        while old != w:
            old = w
            w = w.replace("aa", "")
            if k <= len(w):
                w = w.replace("b" * k, "")
        return w

    for _ in range(q):
        a, b, c, d = map(int, input().split())
        print("YES" if reduce(text[a - 1:b]) == reduce(text[c - 1:d]) else "NO")
    """)],
    hints=[
        "Look for something that no step changes. Start with the number of beads `a`. What can you say about it?",
        "Take k = 3. With the third rule `ab` becomes `bba`. Use it to bring `aba` to a form with all `b` in front. You get `b b a a`, which is `bb`. So `aba` equals `bb`.",
        "Every ribbon can be brought to the form: y beads `b`, then x beads `a`, with y < k and x < 2. When a bead `b` moves to the left past an `a`, it turns into k − 1 beads, which counts as −1.",
        "So a bead `b` counts +1 if an even number of `a` stands before it, and −1 otherwise. Let y be the sum modulo k, and x the number of `a` modulo 2. Show that no step changes (x, y).",
        "Compute (x, y) for every beginning of the long ribbon. The value of a piece l … r follows from the values at l − 1 and r. Watch the signs: if an odd number of `a` stands before l, all signs inside the piece are reversed.",
        "Piece value: `x = X[r] ^ X[l-1]`, `d = Y[r] - Y[l-1]`, `y = (-d if X[l-1] else d) % k`. Two pieces can become each other exactly when both values agree.",
    ],
    proof="""
    For a ribbon w let x(w) be the number of beads `a` modulo 2. Each bead `b` gets the sign +1 if the number of `a` before it is even, otherwise −1. Let y(w) be the sum of the signs modulo k.

    **No step changes (x, y).** Removing or inserting `aa` keeps x, and it keeps the number of `a` before every other bead modulo 2, so all signs stay. A block of k beads `b` has equal signs, and its sum ±k is 0 modulo k. For the third rule, let s be the sign before the place. In `ab` the bead `b` has the sign −s. In the new piece the k − 1 beads `b` have the sign s, together s(k − 1), which is −s modulo k. Both pieces contain one `a`, so nothing changes further to the right.

    **Equal values are enough.** Every ribbon can be turned into the form with y beads `b` followed by x beads `a`, where 0 ≤ y < k and x is 0 or 1. Go through the ribbon from left to right and keep the part already read in the form `b…b a…a`. If the next bead is an `a`, the form is kept. If it is a `b`, let it pass the nearest `a` with the third rule. It becomes k − 1 beads `b`, and each of them now has one `a` less before it. Repeat this until all of them stand in front of every `a`. This ends, because the number of beads `a` to be passed falls each time. At the end remove `aa` and blocks of k beads `b`. The final form is determined by its own values x and y. No step changed them. So two ribbons with equal values reach the same form, and since all steps can be reversed, each can be turned into the other.

    **Pieces.** Let w = uv, where u is the beginning before the piece v. A bead in v has in w the sign that it has in v, multiplied by −1 if x(u) = 1. So y(w) = y(u) ± y(v), and x(w) = x(u) + x(v). Solving for v gives the formula of the program.
    """,
    complexity="O(n + q) time and O(n) memory.",
    failure="Checking a guess on numbers of beads only. Counts are unchanged by the first two rules, and the third changes the number of `b` by k − 2. This makes it tempting to look at counts modulo something, but the order of the beads matters.",
    transfer_q="Replace the third rule by `ab` ↔ `ba`. Which pair of numbers is unchanged now, and how many different classes of ribbons are there?",
)


def gen_e15(rng, i):
    n = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30, 40][i]
    size = [10, 30, 1000, 10 ** 6][i % 4] if n < 8 else [400, 5000, 10 ** 6][i % 3]
    pts = []
    while len(pts) < 2 * n:
        if i % 3 == 1 and len(pts) >= n:
            p = (rng.randint(-size // 8, size // 8), rng.randint(-size // 8, size // 8))
        else:
            p = (rng.randint(-size, size), rng.randint(-size, size))
        if p in pts:
            continue
        slopes = set()
        fine = True
        from math import gcd
        for x, y in pts:
            a, b = x - p[0], y - p[1]
            g = gcd(a, b)
            a, b = a // g, b // g
            if a < 0 or a == 0 and b < 0:
                a, b = -a, -b
            if (a, b) in slopes:
                fine = False
                break
            slopes.add((a, b))
        if fine:
            pts.append(p)
        elif n < 8 and size < 50:
            size += 1
    if i % 3 != 1:
        rng.shuffle(pts)
    return f"{n}\n" + "".join(f"{x} {y}\n" for x, y in pts)


exercise(
    id="B13-E15", slot="checkpoint", title="Garden hoses without a crossing", family="b13-no-crossing-hoses", skill="extremal-principle", level=3000, minutes=65,
    statement="""
    In a garden there are `n` taps and `n` flower beds, all at different points. No three of these points lie on one line. Each tap must be joined to exactly one bed by a straight hose. No two hoses may cross or touch.

    Find such an arrangement, or decide that none exists.
    """,
    input="First line `n`. Then `n` lines `x y` with the taps, then `n` lines `x y` with the beds.",
    output="If no arrangement exists, `-1`. Otherwise one line with `n` numbers: the bed of tap 1, tap 2, …, tap `n`. Any correct arrangement is accepted.",
    constraints="1 ≤ n ≤ 1000, |x|, |y| ≤ 10^6",
    samples=["3\n0 0\n4 1\n1 5\n5 6\n2 2\n7 3\n"],
    tests=["1\n0 0\n5 5\n", "2\n0 0\n10 1\n9 10\n1 9\n", "2\n0 0\n10 1\n1 9\n9 10\n", "4\n-10 0\n-9 3\n-8 5\n-7 8\n10 1\n9 4\n8 6\n7 11\n", "3\n0 0\n1 0\n2 1\n0 9\n1 11\n4 10\n",
           "3\n0 0\n10 0\n5 9\n4 3\n6 2\n5 4\n"],
    gen=gen_e15, n=12,
    solution=r"""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        points = [(data[1 + 2 * j], data[2 + 2 * j]) for j in range(2 * n)]
        partner = [0] * n
        work = [list(range(2 * n))]
        while work:
            group = work.pop()
            if not group:
                continue
            low = min(group, key=lambda v: (points[v][1], points[v][0]))
            x0, y0 = points[low]

            def angle(v):                   # rises with the direction from right to left
                x, y = points[v]
                return (x0 - x) / (y - y0) if y > y0 else float("-inf")

            rest = sorted((v for v in group if v != low), key=angle)
            mine = low < n
            extra, best = 0, None           # extra: points of low's kind minus the others, so far
            for i, v in enumerate(rest):
                if (v < n) != mine and extra == 0:
                    if best is None or abs(2 * i - len(rest)) < abs(2 * best - len(rest)):
                        best = i
                extra += 1 if (v < n) == mine else -1
            a, b = sorted((low, rest[best]))
            partner[a] = b - n + 1
            work.append(rest[:best])
            work.append(rest[best + 1:])
        print(*partner)

    main()
    """,
    oracle=r"""
    n = int(input())
    p = [tuple(map(int, input().split())) for _ in range(2 * n)]

    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0

    def cross(a, b, c, d):
        return side(a, b, c) != side(a, b, d) and side(c, d, a) != side(c, d, b)

    bed = list(range(n, 2 * n))
    again = True
    while again:                            # every exchange makes the total length smaller
        again = False
        for i in range(n):
            for j in range(i):
                if cross(p[i], p[bed[i]], p[j], p[bed[j]]):
                    bed[i], bed[j] = bed[j], bed[i]
                    again = True
    print(*(b - n + 1 for b in bed))
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n = d[0]
        p = [(d[1 + 2 * j], d[2 + 2 * j]) for j in range(2 * n)]
        try:
            bed = [int(x) for x in out.split()]
        except ValueError:
            return False
        if sorted(bed) != list(range(1, n + 1)):
            return False

        def side(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0

        hose = [(p[i], p[n + b - 1]) for i, b in enumerate(bed)]
        for i in range(n):
            for j in range(i):
                (a, b), (c, e) = hose[i], hose[j]
                if side(a, b, c) != side(a, b, e) and side(c, e, a) != side(c, e, b):
                    return False
        return True
    """,
    wrong=[("joins each tap to the nearest free bed", r"""
    n = int(input())
    p = [tuple(map(int, input().split())) for _ in range(2 * n)]
    free = set(range(n))
    out = []
    for i in range(n):
        b = min(sorted(free), key=lambda b: (p[i][0] - p[n + b][0]) ** 2 + (p[i][1] - p[n + b][1]) ** 2)
        free.remove(b)
        out.append(b + 1)
    print(*out)
    """), ("joins taps and beds in the order from left to right", r"""
    n = int(input())
    p = [tuple(map(int, input().split())) for _ in range(2 * n)]
    taps = sorted(range(n), key=lambda i: p[i])
    beds = sorted(range(n), key=lambda i: p[n + i])
    out = [0] * n
    for a, b in zip(taps, beds):
        out[a] = b + 1
    print(*out)
    """), ("always takes the shortest remaining hose", r"""
    n = int(input())
    p = [tuple(map(int, input().split())) for _ in range(2 * n)]
    pairs = sorted(((p[i][0] - p[n + b][0]) ** 2 + (p[i][1] - p[n + b][1]) ** 2, i, b) for i in range(n) for b in range(n))
    out, used = [0] * n, set()
    for _, i, b in pairs:
        if out[i] == 0 and b not in used:
            out[i] = b + 1
            used.add(b)
    print(*out)
    """)],
    hints=[
        "First decide whether the answer can ever be −1. Suppose two hoses cross. Exchange their beds. What happens to the total length?",
        "The two new hoses are together shorter than the crossing ones. So the shortest arrangement of all has no crossing, and an arrangement always exists. How can you find one without looking at total lengths?",
        "Take a point at the border of the whole set, for example the lowest. One hose from it cuts the other points into two groups. When can both groups be treated separately?",
        "Both groups need as many taps as beds. Sort the other points by direction, seen from the lowest point, and count taps and beds from one side.",
        "Let the count be *points of the kind of the lowest point minus the others*. Look for a point of the other kind that is reached with count 0. Join it. Then repeat for the points before it and those after it. Keep the groups on a stack.",
        "There can be several suitable partners. Take the one closest to the middle of the sorted list; then the groups shrink quickly in practice. For directions compare the cross product of the two vectors, or the quotient (x₀ − x) / (y − y₀).",
    ],
    proof="""
    **An arrangement exists.** Take the arrangement with the smallest total length. If the hoses AB and CD cross in X, then |AD| + |CB| < |AX| + |XD| + |CX| + |XB| = |AB| + |CD|, by the triangle inequality, strictly because no three points lie on a line. Exchanging the beds would give a shorter arrangement, a contradiction.

    **The partner of the lowest point P.** All other points lie above P, or at the same height to the right. So their directions fill less than a half circle, and they can be sorted without ambiguity; two equal directions would put three points on a line. Let P be of kind K. Let g_i be the number of points of kind K minus the number of the other kind among the first i of the 2m − 1 points. Then g_0 = 0 and g_{2m−1} = −1, since one point of kind K, namely P, is missing. The values change by 1 per step. So there is a first i with g_i = −1. The i-th point Q is of the other kind, and g_{i−1} = 0. The i − 1 points before it contain as many taps as beds, and so do the points after it. So a suitable partner exists, and the program takes one of these.

    **Separate groups.** The line PQ has all points before Q on one side and all points after it on the other. Hoses within the first group stay strictly on their side, since a half plane contains the segment between any two of its points. The same is true for the second group. So no hose of one group meets PQ or a hose of the other. By induction on the number of points, the groups can be solved independently.

    **The quotient is exact enough.** For points with heights a and b above P, two different quotients differ by at least 1/(ab), while rounding changes a quotient u/a by about 10^−16·u/a. Since u·b ≤ 4·10^12, the order is never wrong.
    """,
    complexity="One group of size s costs O(s log s). In the worst case each step removes only two points, which gives O(n² log n). Balanced partners make it much faster. O(n) memory besides the groups.",
    failure="Exchanging crossing hoses until none is left. It ends, by the argument on lengths, but the number of exchanges can be large, and each one may create new crossings that must be searched for.",
    transfer_q="There are now taps, beds and n lamps, and each tap must be joined with one bed and one lamp in a triangle. Which part of the argument fails first?",
)

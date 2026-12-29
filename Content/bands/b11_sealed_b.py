from authoring import exercise


def gen_e16(rng, i):
    if i < 11:
        n = rng.randint(1, 7)
        xs = sorted(rng.sample(range(0, 16), n))
        gaps = [rng.randint(1, [3, 5, 4][i % 3]) for _ in range(n - 1)]
        top = [3, 9, 5][i % 3]
        low = 0 if i % 4 == 0 else 1
    else:
        n = 220
        xs = sorted(rng.sample(range(0, [1500, 10 ** 9][i - 11]), n))
        gaps = [rng.randint(1, [12, 10 ** 4][i - 11]) for _ in range(n - 1)]
        top, low = 1000, 0
    fees = "".join(f"{x} {rng.randint(low, top)} {rng.randint(low, top)}\n" for x in xs)
    return f"{n}\n{fees}{' '.join(map(str, gaps))}\n"


exercise(
    id="B11-E16", slot="checkpoint", title="New safety distances on the promenade", family="b11-stall-distances", skill="slope-trick", level=2740, minutes=85,
    statement="""
    `n` market stalls stand along a straight promenade. Stall `i` is at metre `x_i`, counted from the station towards the harbour. The stalls are numbered in this direction.

    A new rule demands a distance of at least `g_i` metres between stall `i` and stall `i + 1`. The order of the stalls must stay the same.

    Moving stalls costs money, and the price depends on the stall and on the direction. One metre towards the harbour costs `p_i` euros for stall `i`, one metre towards the station costs `q_i` euros. The promenade is long enough on both sides, so positions below 0 are possible too. All positions are whole metres.

    What is the lowest total price to obey the rule?
    """,
    input="First line `n`. Then `n` lines `x_i p_i q_i`. Last line: `g_1 … g_(n−1)` (empty if n = 1).",
    output="The lowest total price in euros.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ x_1 < x_2 < … < x_n ≤ 10^9, 0 ≤ p_i, q_i ≤ 1000, 1 ≤ g_i ≤ 10^4",
    samples=["3\n0 4 1\n2 3 3\n3 2 9\n3 3\n"],
    tests=["1\n7 5 5\n\n", "2\n0 1 1\n10 1 1\n10\n", "2\n0 5 2\n1 3 9\n4\n", "2\n0 5 0\n1 0 9\n10000\n", "4\n0 1 9\n1 1 9\n2 1 9\n3 9 1\n2 2 2\n", "4\n0 1 1\n1 1 1\n2 1 1\n3 7 7\n2 2 2\n", "5\n1 2 7\n2 6 1\n3 1 1\n4 1 5\n9 3 3\n3 3 3 3\n",
           "3\n0 1000 1000\n1 1 1\n2 1000 1000\n5 5\n"],
    gen=gen_e16, n=13,
    solution="""
    import sys
    from heapq import heappush, heappop

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        gaps = [0] + data[1 + 3 * n:4 * n]
        offset = 0
        price = 0
        corners = []
        for i in range(n):
            offset += gaps[i]
            x, p, q = data[1 + 3 * i:4 + 3 * i]
            a = x - offset
            heappush(corners, (-a, p + q))
            price -= p * a
            rising = p
            while rising:
                place, weight = heappop(corners)
                part = min(weight, rising)
                price -= part * place
                rising -= part
                if weight > part:
                    heappush(corners, (place, weight - part))
        print(price)

    main()
    """,
    oracle="""
    n = int(input())
    stalls = [tuple(map(int, input().split())) for _ in range(n)]
    gaps = list(map(int, input().split())) if n > 1 else []
    far = float("inf")
    if n <= 8 and sum(gaps) <= 60:
        # every whole position in a range that is certainly large enough
        low = stalls[0][0] - sum(gaps)
        places = range(low, stalls[-1][0] + sum(gaps) + 1)
        def fee(i, y):
            x, p, q = stalls[i]
            return p * (y - x) if y >= x else q * (x - y)
        best = [fee(0, y) for y in places]
        for i in range(1, n):
            g = gaps[i - 1]
            best = [fee(i, y) + min(best[:max(0, j - g + 1)], default=far) for j, y in enumerate(places)]
        print(min(best))
    else:
        # some best plan consists of tight groups in which at least one stall does not move
        shift = [0]
        for g in gaps:
            shift.append(shift[-1] + g)
        places = sorted({x - s for (x, p, q), s in zip(stalls, shift)})
        best = [0] * len(places)
        for (x, p, q), s in zip(stalls, shift):
            low = far
            for j, z in enumerate(places):
                low = min(low, best[j])
                y = z + s
                best[j] = low + (p * (y - x) if y >= x else q * (x - y))
        print(min(best))
    """,
    wrong=[("pushes stalls only towards the harbour", """
    n = int(input())
    stalls = [tuple(map(int, input().split())) for _ in range(n)]
    gaps = [0] + (list(map(int, input().split())) if n > 1 else [])
    y, price = -10 ** 18, 0
    for (x, p, q), g in zip(stalls, gaps):
        y = max(x, y + g)
        price += p * (y - x)
    print(price)
    """), ("moves one corner per stall, whatever its weight is", """
    from heapq import heappush, heappop
    n = int(input())
    stalls = [tuple(map(int, input().split())) for _ in range(n)]
    gaps = [0] + (list(map(int, input().split())) if n > 1 else [])
    offset = price = 0
    corners = []
    for (x, p, q), g in zip(stalls, gaps):
        offset += g
        a = x - offset
        heappush(corners, (-a, p + q))
        place, weight = heappop(corners)
        price += p * (-place - a)
        if weight > p:
            heappush(corners, (place, weight - p))
    print(price)
    """), ("uses the mean of both prices", """
    from heapq import heappush, heappop
    n = int(input())
    stalls = [tuple(map(int, input().split())) for _ in range(n)]
    gaps = [0] + (list(map(int, input().split())) if n > 1 else [])
    offset = double = 0
    corners = []
    for (x, p, q), g in zip(stalls, gaps):
        offset += g
        a = x - offset
        m = p + q
        heappush(corners, (-a, 2 * m))
        double -= m * a
        while m:
            place, weight = heappop(corners)
            part = min(weight, m)
            double -= part * place
            m -= part
            if weight > part:
                heappush(corners, (place, weight - part))
    print(double // 2)
    """)],
    hints=[
        "The rule compares neighbours with different distances g_i. Can you choose new coordinates in which the rule only says \"not to the left of the one before\"?",
        "Positions 0, 2, 3 with distances 3, 3. Subtract 0, 3 and 6. You get 0, −1, −3, and the new values must not fall from one stall to the next.",
        "Let f(z) be the lowest price for the first stalls if the last one has new coordinate at most z. f is convex, never rises, and is flat from some point on. What does the next stall add?",
        "Stall i adds a V with slope −q_i on the left and p_i on the right. So the slope changes by p_i + q_i at its corner. Keep the corners with these weights in a heap, the largest place on top.",
        "Push (a, p + q). Now the function rises with slope p at the far right. Take weight p away from the largest corners, splitting the last one if needed. The minimum changes by Σ (part · place) − p · a.",
        "`price -= p * a`, then `while rising:` pop the top, `part = min(weight, rising)`, `price += part * place`, and push the rest of the weight back.",
    ],
    proof="With G_i = g_1 + … + g_(i−1) and z_i = y_i − G_i, the rule becomes z_1 ≤ z_2 ≤ … ≤ z_n, and stall i wants to be at a_i = x_i − G_i. Let F(z) be the lowest price for the stalls so far with the last one at z or lower. By induction F is convex, does not rise, and is described by its minimum m and corners c with weights: F(z) = m + Σ weight · max(0, c − z). Stall i gives h = F + p · max(0, z − a) + q · max(0, a − z). Since max(0, z − a) = (z − a) + max(0, a − z), this is h(z) = m + p(z − a) + Σ weight · max(0, c − z), with the new corner (a, p + q) included. \"At z or lower\" replaces h by its smallest value up to z, which cuts off the rising part on the right. The slope at the far right is p, and it falls by the weight of each corner passed on the way to the left. The minimum is reached where the weights passed add up to p. Going there from the largest corner gives the value m − p · a + Σ part · place, where the parts add up to p. The remaining corners describe the new F exactly. The corners always hold at least weight p + q ≥ p, so the heap does not run empty. All corners are whole numbers, so whole metres are no restriction.",
    complexity="Each stall pushes one corner and splits at most one. Every other removal deletes a corner for good. So there are O(n) heap operations and O(n log n) time. The price stays below 2·10^5 · 1000 · 3·10^9 = 6·10^17.",
    failure="Moving exactly one corner per stall, as with equal prices. With weights, one stall can use up several corners or only a part of one.",
    transfer_q="The rule now also sets a largest distance u_i between neighbours. Which part that was thrown away here do you have to keep, and what happens to it from stall to stall?",
)


def gen_e17(rng, i):
    if i < 11:
        r, c = [(3, 3), (4, 3), (3, 4), (2, 5), (1, 4), (4, 1), (2, 6), (3, 4), (4, 3), (6, 2), (3, 3)][i]
        top, stone = [4, 9, 3][i % 3], 0.2
    else:
        r, c = [(14, 16), (18, 11)][i - 11]
        top, stone = [9, 40][i - 11], 0.12
    rows = []
    for _ in range(r):
        rows.append(" ".join(str(-1 if rng.random() < stone else rng.choice([0, rng.randint(1, top), rng.randint(1, top)])) for _ in range(c)))
    return f"{r} {c}\n" + "\n".join(rows) + "\n"


exercise(
    id="B11-E17", slot="checkpoint", title="Keeping the cellar dry", family="b11-dry-cellar", skill="cut-duality", level=2700, minutes=70,
    statement="""
    A plan shows the ground under a house as a grid with `r` rows and `c` columns. Rain can enter every cell of the top row. From a wet cell, water spreads to the cells above, below, to the left and to the right of it, but not diagonally. The sides of the plan are solid rock. The cellar lies below the bottom row: it gets wet as soon as any cell of the bottom row is wet.

    You may fill cells with clay. No water can enter a filled cell. Filling costs a different amount in each cell. Cells with cost 0 are tight already. Cells marked `-1` contain a pipe and cannot be filled.

    What is the lowest cost to keep the cellar dry?
    """,
    input="First line `r` and `c`. Then `r` lines with `c` numbers each, from top to bottom.",
    output="The lowest total cost, or `-1` if the cellar cannot be protected.",
    constraints="1 ≤ r, c and r · c ≤ 2·10^5. All costs are between −1 and 10^9.",
    samples=["4 5\n9 9 9 1 9\n9 2 9 9 1\n1 9 1 9 9\n9 9 9 1 9\n", "3 3\n4 -1 4\n4 -1 4\n4 -1 4\n"],
    tests=["1 1\n5\n", "1 1\n-1\n", "1 3\n2 0 7\n", "3 1\n4\n6\n3\n", "2 2\n1 9\n9 1\n", "5 5\n1 9 1 1 1\n1 9 1 9 1\n1 9 1 9 1\n1 9 1 9 1\n1 1 1 9 1\n", "2 3\n0 0 0\n5 5 5\n", "3 4\n1 -1 9 9\n-1 1 -1 1\n9 9 1 -1\n", "5 7\n1 9 9 9 9 9 9\n9 1 9 1 1 9 9\n9 1 9 1 9 1 9\n9 1 9 1 9 9 1\n9 9 1 9 9 9 9\n"],
    gen=gen_e17, n=13,
    solution="""
    import sys
    from heapq import heappush, heappop

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        r, c = data[0], data[1]
        # a frame of forbidden cells around the plan
        wide = c + 2
        cost = [-1] * (wide * (r + 2))
        for i in range(r):
            cost[(i + 1) * wide + 1:(i + 1) * wide + 1 + c] = data[2 + i * c:2 + (i + 1) * c]
        far = float("inf")
        best = [far] * len(cost)
        heap = []
        for v in range(wide + 1, (r + 1) * wide, wide):
            if cost[v] >= 0:
                best[v] = cost[v]
                heappush(heap, (cost[v], v))
        steps = (-wide - 1, -wide, -wide + 1, -1, 1, wide - 1, wide, wide + 1)
        while heap:
            d, v = heappop(heap)
            if d > best[v]:
                continue
            if v % wide == c:
                print(d)
                return
            for s in steps:
                w = v + s
                if cost[w] >= 0 and d + cost[w] < best[w]:
                    best[w] = d + cost[w]
                    heappush(heap, (best[w], w))
        print(-1)

    main()
    """,
    oracle="""
    from collections import deque
    r, c = map(int, input().split())
    cost = [list(map(int, input().split())) for _ in range(r)]
    cells = [(i, j) for i in range(r) for j in range(c)]
    if r * c <= 12:
        # try every set of filled cells and let it rain
        best = -1
        for plan in range(1 << (r * c)):
            filled = {cells[b] for b in range(r * c) if plan >> b & 1}
            if any(cost[i][j] < 0 for i, j in filled):
                continue
            price = sum(cost[i][j] for i, j in filled)
            if 0 <= best <= price:
                continue
            wet = {(0, j) for j in range(c)} - filled
            todo = list(wet)
            while todo:
                i, j = todo.pop()
                for cell in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= cell[0] < r and 0 <= cell[1] < c and cell not in wet and cell not in filled:
                        wet.add(cell)
                        todo.append(cell)
            if all(i < r - 1 for i, j in wet):
                best = price
        print(best)
    else:
        # how much water could flow if each cell lets through as much as it costs: the smallest barrier is as large
        endless = 10 ** 15
        room = {}
        def link(a, b, amount):
            room.setdefault(a, {})[b] = room.setdefault(a, {}).get(b, 0) + amount
            room.setdefault(b, {}).setdefault(a, 0)
        for i, j in cells:
            link((i, j, 0), (i, j, 1), endless if cost[i][j] < 0 else cost[i][j])
            if i == 0:
                link("sky", (i, j, 0), endless)
            if i == r - 1:
                link((i, j, 1), "cellar", endless)
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c:
                    link((i, j, 1), (a, b, 0), endless)
        total = 0
        while total < endless:
            came, queue = {"sky": None}, deque(["sky"])
            while queue and "cellar" not in came:
                v = queue.popleft()
                for w, amount in room[v].items():
                    if amount and w not in came:
                        came[w] = v
                        queue.append(w)
            if "cellar" not in came:
                break
            path, v = [], "cellar"
            while came[v] is not None:
                path.append((came[v], v))
                v = came[v]
            push = min(room[a][b] for a, b in path)
            for a, b in path:
                room[a][b] -= push
                room[b][a] += push
            total += push
        print(-1 if total >= endless else total)
    """,
    wrong=[("builds a barrier whose cells touch along their sides", """
    from heapq import heappush, heappop
    r, c = map(int, input().split())
    cost = [list(map(int, input().split())) for _ in range(r)]
    best, heap = {}, [(cost[i][0], i, 0) for i in range(r) if cost[i][0] >= 0]
    heap.sort()
    answer = -1
    while heap:
        d, i, j = heappop(heap)
        if (i, j) in best:
            continue
        best[i, j] = d
        if j == c - 1:
            answer = d
            break
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < r and 0 <= b < c and cost[a][b] >= 0:
                heappush(heap, (d + cost[a][b], a, b))
    print(answer)
    """), ("lets the barrier only go to the right", """
    r, c = map(int, input().split())
    cost = [list(map(int, input().split())) for _ in range(r)]
    far = float("inf")
    fee = [[far if x < 0 else x for x in row] for row in cost]
    best = [fee[i][0] for i in range(r)]
    for j in range(1, c):
        best = [fee[i][j] + min(best[max(0, i - 1):i + 2]) for i in range(r)]
    print(-1 if min(best) == far else min(best))
    """), ("fills one complete row", """
    r, c = map(int, input().split())
    rows = [list(map(int, input().split())) for _ in range(r)]
    print(min((sum(row) for row in rows if min(row) >= 0), default=-1))
    """)],
    hints=[
        "Water needs a connected way from the top to the bottom. What does a set of filled cells look like that stops *every* such way?",
        "A grid of 2 × 2 cells. Fill the upper left and the lower right one. Can water get through? The two filled cells touch only at a corner.",
        "A chain of filled cells from the left side to the right side stops all water, even if neighbours in the chain touch only at corners. And if there is no such chain, water finds a way.",
        "So you are looking for the cheapest chain from the left column to the right column with steps in all eight directions. The price of a chain is the sum over its cells.",
        "Start with all cells of the left column at their own cost. Take the cheapest cell again and again and extend to its eight neighbours. The first cell of the right column that is taken gives the answer. Skip cells with −1.",
        "The cost lies on the cells, not on the steps: `best[w] = best[v] + cost[w]`. If the search ends without reaching the right column, print −1.",
    ],
    proof="First: a chain of filled cells from the left to the right column, with steps in eight directions, stops the water. A way of the water uses side steps only. Drawn as a line, it would have to cross the line of the chain. Two such lines can cross only in a common cell, because a side step runs between two cells with a common side, while a diagonal step runs through a corner, where no side step passes. A common cell would be filled and wet at once, which is impossible. Second: suppose a set of filled cells contains no such chain. Let L be the filled cells that can be reached from the left side by steps over filled cells in eight directions, together with the solid rock on the left. L does not reach the right column. Follow the border of L on its right side from the top edge of the plan to the bottom edge. Every cell that touches this border from outside, along a side or at a corner, is not filled, otherwise it would belong to L. These cells follow each other along common sides, so they are a way for the water from the top to the bottom row. So exactly the sets that contain a chain keep the cellar dry. As costs are not negative, a cheapest set is a cheapest chain, and the search with smallest cost first finds it.",
    complexity="O(N log N) for N = r · c cells, with at most 8 edges per cell. A maximum flow on the same grid gives the same number but is far slower for 2·10^5 cells.",
    failure="Requiring that filled cells share sides. The barrier may go diagonally, because the water may not.",
    transfer_q="Now water can also spread diagonally. What must the chain look like then? And why do the four and the eight directions always change places?",
)


def gen_e18(rng, i):
    big = i >= 11
    q = 420 if big else rng.randint(3, 14)
    bits = [60, 12][i - 11] if big else [3, 4, 6][i % 3]
    rows = []
    for j in range(1, q + 1):
        if rng.random() < 0.6 and j < q:
            span = rng.choice([0, 2, 5, 60 if big else 9])
            rows.append(f"1 {rng.randrange(1 << bits)} {min(q, j + rng.randint(0, span))}\n")
        else:
            rows.append(f"2 {rng.randrange(1 << bits)}\n")
    return f"{q}\n" + "".join(rows)


exercise(
    id="B11-E18", slot="checkpoint", title="Cards with a last day", family="b11-expiring-cards", skill="xor-basis", level=2760, minutes=80,
    statement="""
    A display shows a number. If you put a card with the number `x` into the machine, the display changes from `d` to `d ⊕ x` (bitwise exclusive or). You get the card back afterwards, but you may use each card only once per round.

    There are `q` days with one event each.

    - `1 x t`: on this day you receive a card with the number `x`. It can be used from today up to and including day `t`.
    - `2 d`: today there is a round. The display starts at `d`. You may use any of the cards that are valid today, or none. What is the largest number you can make the display show at the end?

    The numbers are locked. Let `last` be the answer to the most recent round, or 0 if there was none. The true value of `x` or `d` is the given one ⊕ `last`. The day `t` is not locked. So you can only read an event after you have answered the rounds before it.
    """,
    input="First line `q`. Then `q` lines, the events of days 1 to q.",
    output="One number per round.",
    constraints="1 ≤ q ≤ 2·10^5, given values between 0 and 2^60 − 1, for an event on day j: j ≤ t ≤ q",
    samples=["7\n1 5 7\n1 3 4\n2 0\n1 14 5\n2 7\n2 14\n2 9\n"],
    tests=["1\n2 9\n", "2\n1 6 2\n2 1\n", "3\n1 6 1\n2 1\n2 7\n", "5\n1 4 3\n1 4 5\n2 0\n2 4\n2 4\n", "6\n1 7 4\n1 5 6\n1 2 5\n2 0\n2 7\n2 7\n", "6\n1 6 6\n1 5 4\n1 3 5\n2 0\n2 6\n2 6\n", "3\n1 1152921504606846975 3\n2 0\n2 576460752303423488\n", "4\n1 0 4\n2 3\n1 3 4\n2 3\n"],
    gen=gen_e18, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        number = [0] * 61
        until = [0] * 61
        last, p = 0, 1
        out = []
        for day in range(1, data[0] + 1):
            x = data[p + 1] ^ last
            if data[p] == 1:
                t = data[p + 2]
                p += 3
                while x:
                    b = x.bit_length()
                    if until[b] < t:
                        x, number[b] = number[b], x
                        t, until[b] = until[b], t
                        if t < day:
                            break
                    x ^= number[b]
            else:
                p += 2
                for b in range(60, 0, -1):
                    if until[b] >= day and not x >> (b - 1) & 1:
                        x ^= number[b]
                last = x
                out.append(x)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    q = int(input())
    cards, last = [], 0
    for day in range(1, q + 1):
        event = list(map(int, input().split()))
        x = event[1] ^ last
        if event[0] == 1:
            cards.append((x, event[2]))
            continue
        valid = {c for c, t in cards if t >= day}
        if len(valid) <= 12 or max(valid | {x}) < 4096:
            shown = {x}
            for c in valid:
                shown |= {d ^ c for d in shown}
            last = max(shown)
        else:
            rows = []
            for c in valid:
                for row in rows:
                    c = min(c, c ^ row)
                if c:
                    rows.append(c)
            for row in sorted(rows, reverse=True):
                x = max(x, x ^ row)
            last = x
        print(last)
    """,
    wrong=[("keeps the card that came first", """
    q = int(input())
    number, until = [0] * 61, [0] * 61
    last = 0
    for day in range(1, q + 1):
        event = list(map(int, input().split()))
        x = event[1] ^ last
        if event[0] == 1:
            while x:
                b = x.bit_length()
                if until[b] < day:
                    number[b], until[b] = x, event[2]
                    break
                x ^= number[b]
        else:
            for b in range(60, 0, -1):
                if until[b] >= day:
                    x = max(x, x ^ number[b])
            last = x
            print(x)
    """), ("never takes a card away", """
    q = int(input())
    number, last = [0] * 61, 0
    for _ in range(q):
        event = list(map(int, input().split()))
        x = event[1] ^ last
        if event[0] == 1:
            while x and number[x.bit_length()]:
                x ^= number[x.bit_length()]
            if x:
                number[x.bit_length()] = x
        else:
            for b in range(60, 0, -1):
                x = max(x, x ^ number[b])
            last = x
            print(x)
    """), ("replaces a card that ends earlier and forgets it", """
    q = int(input())
    number, until = [0] * 61, [0] * 61
    last = 0
    for day in range(1, q + 1):
        event = list(map(int, input().split()))
        x = event[1] ^ last
        if event[0] == 1:
            t = event[2]
            while x:
                b = x.bit_length()
                if until[b] < t:
                    number[b], until[b] = x, t
                    break
                x ^= number[b]
        else:
            for b in range(60, 0, -1):
                if until[b] >= day:
                    x = max(x, x ^ number[b])
            last = x
            print(x)
    """)],
    hints=[
        "First assume that cards never expire. Which small collection of numbers is enough to answer every round, however many cards you have?",
        "Cards 5 (valid for a long time) and 4 (ends tomorrow) both have the highest digit 2. Only one can stand for this digit. Which one, and what do you do with the other?",
        "If you may choose between two numbers with the same highest digit, keep the one that stays valid longer. The other one still carries information: reduce it and pass it on to a lower digit.",
        "Per binary digit store one number with this highest digit and the last day on which it can be used. A combination of several cards is valid until the first of them ends.",
        "Insert (x, t): at the highest digit b of x, if the stored entry ends earlier than t, swap both. Stop if what you hold has expired. Otherwise x ^= stored number, t stays the smaller one, and go on. For a round: from high to low, use an entry only if it is still valid and makes the display larger.",
        "After a swap you hold the older number with its earlier day `t`. An empty place has day 0, so it is always swapped, and what you hold afterwards counts as expired. Then the insertion is finished.",
    ],
    proof="Claim: for every day T from today on, the stored numbers with last day ≥ T produce the same set of results as all cards with last day ≥ T. This is true at the start. Insert a card (x, t). Consider one step at digit b with stored entry (y, u) and card in hand (x, t). Let the larger of the two days be M, the smaller one m. After the step, the number with day M is stored, and x ⊕ y with day m is in hand. For T ≤ m both numbers count before and after, and {x, y} produces the same as {number with day M, x ⊕ y}. For m < T ≤ M only the number with day M counts, before and after. For T > M neither counts. So no step changes the set for any T. The number in hand gets a smaller highest digit each time and ends at 0 or in an empty place. A number in hand that has already expired may be dropped, because only days from today on matter. So on day T = today, the valid stored numbers produce exactly what the valid cards can produce. Their highest digits differ. Going from high to low, taking a number exactly if the digit of the display is 0 fixes the best possible value of this digit, and lower entries do not touch it again.",
    complexity="At most 60 steps per event, so O(60 · q) time, and O(60) memory for the numbers, no matter how many cards are valid.",
    failure="Keeping the number that came first. When it ends, a later card that could have taken its place is long gone.",
    transfer_q="Now the last day is unknown when a card arrives, and an event may take back any card at once. Why does this method fail? Which one works if all events are known in advance?",
)

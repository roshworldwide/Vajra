from authoring import exercise


def gen_e09(rng, i):
    big = i >= 11
    n = 450 if big else rng.randint(2, 9)
    q = 120 if big else rng.randint(2, 6)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    rows = []
    for v in range(1, n):
        low = 0 if i % 3 == 0 else max(0, v - 2)
        rows.append(f"{label[rng.randint(low, v - 1)]} {label[v]} {rng.randint(1, 10 ** 6 if big else 5)}\n")
    rng.shuffle(rows)
    for _ in range(q):
        k = rng.randint(1, min(n, 14))
        rows.append(f"{k} {' '.join(map(str, rng.sample(range(1, n + 1), k)))}\n")
    return f"{n} {q}\n" + "".join(rows)


exercise(
    id="B11-E09", slot="debug", title="The meeting place that costs less than nothing", family="b11-meeting-place-chain", skill="virtual-trees", level=2640, minutes=50,
    statement="""
    `n` villages are connected by n − 1 roads. On each of `q` evenings some friends, all from different villages, want to meet in one village. It may be any village, also one where nobody of them lives. They choose it so that the sum of their ways there is as small as possible.

    The program below should print this smallest sum for each evening. In tests with friends who live far apart it was always right. But when some friends live one behind the other on the same road out of town, the result can be too small, and once it was even negative.

    Find a smallest example, explain what is counted wrongly, and repair the program. It must stay fast enough for the limits.
    """,
    input="First line `n` and `q`. Then n − 1 lines `a b len`. Then `q` lines: the number `k` of friends and their `k` different villages.",
    output="One number per evening.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ len ≤ 10^6, k ≥ 1. All k together are at most 2·10^5.",
    samples=["7 2\n1 2 3\n1 3 1\n2 4 2\n2 5 5\n3 6 1\n3 7 4\n3 4 5 6\n2 4 7\n"],
    tests=["1 1\n1 1\n", "2 1\n1 2 5\n2 1 2\n", "4 2\n1 2 1\n2 3 1\n3 4 1\n3 2 3 4\n2 4 3\n", "4 3\n1 2 2\n2 3 2\n1 4 7\n3 2 3 4\n3 1 2 3\n2 3 2\n", "6 2\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n1 6 9\n5 2 3 4 5 6\n4 2 3 4 5\n",
           "5 2\n5 4 1000000\n4 3 1000000\n3 2 1000000\n2 1 1000000\n5 1 2 3 4 5\n3 5 4 1\n"],
    gen=gen_e09, n=13,
    starter="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        near = [[] for _ in range(n + 1)]
        p = 2
        for _ in range(n - 1):
            a, b, length = data[p], data[p + 1], data[p + 2]
            near[a].append((b, length))
            near[b].append((a, length))
            p += 3
        place = [-1] * (n + 1)
        above, far = [], []
        stack = [(1, 0, 0)]
        while stack:
            v, up, d = stack.pop()
            here = len(above)
            place[v] = here
            above.append(up)
            far.append(d)
            for w, length in near[v]:
                if place[w] < 0:
                    stack.append((w, here, d + length))
        table = [above]
        width = 1
        while 2 * width <= n:
            last = table[-1]
            table.append([min(last[i], last[i + width]) for i in range(n - 2 * width + 1)])
            width *= 2

        def meet(a, b):
            if a == b:
                return a
            level = (b - a).bit_length() - 1
            return min(table[level][a + 1], table[level][b - (1 << level) + 1])

        out = []
        for _ in range(q):
            k = data[p]
            homes = sorted(place[v] for v in data[p + 1:p + 1 + k])
            p += 1 + k
            crossings = {meet(a, b) for a, b in zip(homes, homes[1:])}
            nodes = sorted(homes + list(crossings))
            count = dict.fromkeys(nodes, 0)
            for v in homes:
                count[v] = 1
            total = 0
            for i in range(len(nodes) - 1, 0, -1):
                v = nodes[i]
                up = meet(nodes[i - 1], v)
                total += (far[v] - far[up]) * min(count[v], k - count[v])
                count[up] += count[v]
            out.append(total)
        print("\\n".join(map(str, out)))

    main()
    """,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        near = [[] for _ in range(n + 1)]
        p = 2
        for _ in range(n - 1):
            a, b, length = data[p], data[p + 1], data[p + 2]
            near[a].append((b, length))
            near[b].append((a, length))
            p += 3
        place = [-1] * (n + 1)
        above, far = [], []
        stack = [(1, 0, 0)]
        while stack:
            v, up, d = stack.pop()
            here = len(above)
            place[v] = here
            above.append(up)
            far.append(d)
            for w, length in near[v]:
                if place[w] < 0:
                    stack.append((w, here, d + length))
        table = [above]
        width = 1
        while 2 * width <= n:
            last = table[-1]
            table.append([min(last[i], last[i + width]) for i in range(n - 2 * width + 1)])
            width *= 2

        def meet(a, b):
            if a == b:
                return a
            level = (b - a).bit_length() - 1
            return min(table[level][a + 1], table[level][b - (1 << level) + 1])

        out = []
        for _ in range(q):
            k = data[p]
            homes = sorted(place[v] for v in data[p + 1:p + 1 + k])
            p += 1 + k
            nodes = sorted(set(homes) | {meet(a, b) for a, b in zip(homes, homes[1:])})
            count = dict.fromkeys(nodes, 0)
            for v in homes:
                count[v] = 1
            total = 0
            for i in range(len(nodes) - 1, 0, -1):
                v = nodes[i]
                up = meet(nodes[i - 1], v)
                total += (far[v] - far[up]) * min(count[v], k - count[v])
                count[up] += count[v]
            out.append(total)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    p = 2
    for _ in range(n - 1):
        a, b, length = data[p:p + 3]
        near[a].append((b, length))
        near[b].append((a, length))
        p += 3
    known = {}
    def distances(s):
        if s not in known:
            dist, todo = [0] * (n + 1), [(s, 0)]
            while todo:
                v, came = todo.pop()
                for w, length in near[v]:
                    if w != came:
                        dist[w] = dist[v] + length
                        todo.append((w, v))
            known[s] = dist
        return known[s]
    for _ in range(q):
        k = data[p]
        ways = [distances(v) for v in data[p + 1:p + 1 + k]]
        p += 1 + k
        print(min(sum(column) for column in list(zip(*ways))[1:]))
    """,
    wrong=[("only hides negative results", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    p = 2
    for _ in range(n - 1):
        a, b, length = data[p:p + 3]
        near[a].append((b, length))
        near[b].append((a, length))
        p += 3
    up, order = {1: (0, 0)}, [1]
    for v in order:
        for w, length in near[v]:
            if w not in up:
                up[w] = (v, length)
                order.append(w)
    for _ in range(q):
        k = data[p]
        homes = set(data[p + 1:p + 1 + k])
        p += 1 + k
        count = dict.fromkeys([0] + order, 0)
        total = 0
        for v in reversed(order):
            count[v] = count[v] * (2 if v in homes and count[v] else 1) + (v in homes)
            if v != 1:
                total += up[v][1] * max(0, min(count[v], k - count[v]))
                count[up[v][0]] += count[v]
        print(total)
    """), ("removes the friend together with the double entry", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    p = 2
    for _ in range(n - 1):
        a, b, length = data[p:p + 3]
        near[a].append((b, length))
        near[b].append((a, length))
        p += 3
    up, order = {1: (0, 0)}, [1]
    for v in order:
        for w, length in near[v]:
            if w not in up:
                up[w] = (v, length)
                order.append(w)
    for _ in range(q):
        k = data[p]
        homes = set(data[p + 1:p + 1 + k])
        p += 1 + k
        count = dict.fromkeys([0] + order, 0)
        total = 0
        for v in reversed(order):
            if v in homes and count[v] == 0:
                count[v] = 1
            if v != 1:
                total += up[v][1] * min(count[v], k - count[v])
                count[up[v][0]] += count[v]
        print(total)
    """)],
    hints=[
        "How can a sum of distances become negative? Which factor in the line that adds to `total` can drop below 0?",
        "Four villages: 1–2–3 in a row and 4 beside 1. Friends in 2, 3 and 4. Write down the list `nodes` that the program builds.",
        "The friends in 2 and 3 meet at 2 on the way to the root. So village 2 enters the list twice: once as a home, once as a crossing.",
        "Follow the loop for two equal neighbours in the list. Their meeting point is the village itself, so its count is added to itself.",
        "Each village must appear once in the list. A home that is also a crossing is one node with count 1.",
        "Join the two collections as sets before sorting: `sorted(set(homes) | crossings)`.",
    ],
    proof="If the friends' homes are split by a road into c and k − c, then at least min(c, k − c) of them use it, wherever they meet. A place to which every road leads the larger side reaches this bound on all roads at once: from any village, walk over a road whenever strictly more than half of the friends live beyond it. The walk never turns back, so it ends. So the smallest sum is Σ length · min(c, k − c). On the small tree this needs the correct c for each way to a parent. If a home u is also a crossing, the old list contains it twice. When the loop reaches the later copy, the parent is u itself with length 0, and the line `count[up] += count[v]` doubles the count. Everything above u then works with a count that is too large, even above k, which makes min(c, k − c) negative. With a set, each node occurs once, its parent is a different node, and every count is passed on exactly once. The fault needs two friends of whom one lives on the way from the other to village 1, and another node above them.",
    complexity="O(n log n) preparation and O(k log k) per evening. The sums stay below 2·10^5 · 2·10^11 = 4·10^16.",
    failure="Cutting negative values off at 0. Counts between k/2 and k are wrong as well, and they give results that look harmless.",
    transfer_q="Several friends may now live in the same village. Which line has to change, and why would removing duplicates carelessly be a mistake here?",
)


def gen_e10(rng, i):
    big = i >= 11
    n = 420 if big else rng.randint(1, 11)
    top = [9, 10 ** 9][i - 11] if big else [2, 3, 6][i % 3]
    rows = []
    for _ in range(n):
        if rows and rng.random() < 0.2:
            rows.append(rng.choice(rows))
        else:
            rows.append(f"{rng.randint(1, top)} {rng.randint(1, top)} {rng.randint(1, top)}\n")
    return f"{n}\n" + "".join(rows)


exercise(
    id="B11-E10", slot="debug", title="Which boxes fit inside?", family="b11-boxes-with-twins", skill="offline-divide-conquer", level=2610, minutes=45,
    statement="""
    A warehouse owns `n` boxes with the measures width, height and depth. The walls are so thin that a box *fits* into another one if none of its three measures is larger. Boxes are never turned. So a box fits into any other box with exactly the same measures, and the other way round too.

    For each box, count the other boxes that fit into it, looking at one box at a time.

    The program below has been correct for years. Then the warehouse bought a series of standard boxes, and a few counts are now too low. Find the smallest warehouse that shows the fault and repair the program.
    """,
    input="First line `n`. Then `n` lines with width, height and depth of a box.",
    output="`n` lines: the counts in the order of the input.",
    constraints="1 ≤ n ≤ 10^5, all measures between 1 and 10^9",
    samples=["5\n2 2 2\n3 2 2\n1 5 1\n3 5 2\n2 2 1\n"],
    tests=["1\n4 4 4\n", "2\n5 5 5\n5 5 5\n", "4\n1 1 1\n2 2 2\n1 1 1\n1 1 1\n", "3\n1 2 3\n3 2 1\n2 1 3\n", "6\n2 3 4\n2 3 4\n2 3 5\n2 4 4\n3 3 4\n1 3 4\n", "4\n1000000000 1 1\n1000000000 1 1\n1 1000000000 1\n1000000000 1000000000 1\n"],
    gen=gen_e10, n=13,
    starter="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        boxes = list(zip(data[1::3], data[2::3], data[3::3]))
        level = {d: r for r, d in enumerate(sorted({b[2] for b in boxes}), 1)}
        top = len(level)
        order = sorted(range(n), key=lambda i: boxes[i])
        fits = [0] * n
        tree = [0] * (top + 1)

        def add(y, amount):
            while y <= top:
                tree[y] += amount
                y += y & -y

        def up_to(y):
            total = 0
            while y > 0:
                total += tree[y]
                y -= y & -y
            return total

        width = 1
        while width < n:
            for lo in range(0, n - width, 2 * width):
                early, late = order[lo:lo + width], order[lo + width:lo + 2 * width]
                k = 0
                for j in late:
                    while k < len(early) and boxes[early[k]][1] <= boxes[j][1]:
                        add(level[boxes[early[k]][2]], 1)
                        k += 1
                    fits[j] += up_to(level[boxes[j][2]])
                for i in early[:k]:
                    add(level[boxes[i][2]], -1)
                order[lo:lo + 2 * width] = sorted(early + late, key=lambda i: boxes[i][1])
            width *= 2
        print("\\n".join(map(str, fits)))

    main()
    """,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        boxes = list(zip(data[1::3], data[2::3], data[3::3]))
        twins = {}
        for b in boxes:
            twins[b] = twins.get(b, 0) + 1
        kinds = sorted(twins)
        number = [twins[b] for b in kinds]
        level = {d: r for r, d in enumerate(sorted({b[2] for b in kinds}), 1)}
        top = len(level)
        height = [b[1] for b in kinds]
        depth = [level[b[2]] for b in kinds]
        m = len(kinds)
        fits = [c - 1 for c in number]
        tree = [0] * (top + 1)
        order = list(range(m))

        def add(y, amount):
            while y <= top:
                tree[y] += amount
                y += y & -y

        def up_to(y):
            total = 0
            while y > 0:
                total += tree[y]
                y -= y & -y
            return total

        width = 1
        while width < m:
            for lo in range(0, m - width, 2 * width):
                early, late = order[lo:lo + width], order[lo + width:lo + 2 * width]
                k = 0
                for j in late:
                    while k < len(early) and height[early[k]] <= height[j]:
                        add(depth[early[k]], number[early[k]])
                        k += 1
                    fits[j] += up_to(depth[j])
                for i in early[:k]:
                    add(depth[i], -number[i])
                order[lo:lo + 2 * width] = sorted(early + late, key=height.__getitem__)
            width *= 2
        answer = dict(zip(kinds, fits))
        print("\\n".join(str(answer[b]) for b in boxes))

    main()
    """,
    oracle="""
    n = int(input())
    boxes = [tuple(map(int, input().split())) for _ in range(n)]
    for j, big in enumerate(boxes):
        print(sum(i != j and all(x <= y for x, y in zip(small, big)) for i, small in enumerate(boxes)))
    """,
    wrong=[("throws twins away", """
    n = int(input())
    boxes = [tuple(map(int, input().split())) for _ in range(n)]
    kinds = set(boxes)
    for big in boxes:
        print(sum(small != big and all(x <= y for x, y in zip(small, big)) for small in kinds))
    """), ("counts the box itself as well", """
    n = int(input())
    boxes = [tuple(map(int, input().split())) for _ in range(n)]
    for big in boxes:
        same = boxes.count(big)
        print(sum(all(x <= y for x, y in zip(small, big)) for small in boxes) - (same == 1))
    """), ("counts twins for only one neighbour in the sorted list", """
    n = int(input())
    boxes = [tuple(map(int, input().split())) for _ in range(n)]
    order = sorted(range(n), key=lambda i: boxes[i])
    count = [0] * n
    for p, j in enumerate(order):
        count[j] = sum(all(x <= y for x, y in zip(boxes[i], boxes[j])) for i in order[:p])
        if p + 1 < n and boxes[order[p + 1]] == boxes[j]:
            count[j] += 1
    print("\\n".join(map(str, count)))
    """)],
    hints=[
        "The program lets a box count only boxes that stand *before* it in the sorted list. When can a box that stands after it fit into it?",
        "If box X fits into box Y and stands after it in the order (width, height, depth), what follows for their measures?",
        "Then no measure of X is larger, but X is not smaller in the order either. So all three are equal. Two boxes 5 5 5 are enough: the answers should be 1 and 1.",
        "The rest of the program is right. Only twins need treatment: each of c equal boxes fits into the c − 1 others.",
        "Work with the *different* boxes and remember how often each one occurs. Insert this number into the tree instead of 1. At the end add c − 1.",
        "Count with a dictionary `twins[b]`. Start with `fits = [c - 1 for c in number]`, and print the result of its kind for each box.",
    ],
    proof="Let X fit into Y with X ≠ Y as triples. Then the first measure in which they differ is smaller for X, so X stands before Y in the sorted list of different boxes. The method checks each pair of positions exactly once, with the earlier one in the early block. It uses ≤ for the height, by inserting before asking, and ≤ for the depth, by including the own level. The width is fine by the order. So for each kind Y it adds the numbers of all kinds X ≠ Y that fit. The other boxes of the same kind contribute c − 1. The old program had single boxes in its list. For equal triples only the later one saw the earlier one, so the first of c twins missed c − 1 boxes, the second c − 2, and so on. For lists without twins both versions agree.",
    complexity="O(n log² n) time and O(n) memory. Comparing all pairs needs 10^10 steps for n = 10^5.",
    failure="Removing duplicates and forgetting how many there were. Then the boxes that contain twins count them only once.",
    transfer_q="Boxes may now be turned freely. Which step before sorting reduces this to the present task? Does it create new twins?",
)


def gen_e11(rng, i):
    k = rng.randint(1, 3) if i < 9 else [400, 300, 200][i - 9]
    if i < 9:
        piles = [rng.randint(1, [5, 9, 14][i % 3]) for _ in range(k)]
    else:
        top = [30, 1500, 10 ** 18][i - 9]
        piles = [rng.randint(1, top) for _ in range(k)]
        if i == 9:
            piles += piles
    return f"{len(piles)}\n{' '.join(map(str, piles))}\n"


exercise(
    id="B11-E11", slot="contrast", title="At most half of a pile", family="b11-at-most-half", skill="grundy-games", level=2620, minutes=45,
    statement="""
    There are `k` piles of coins on a table. Two players take turns. A move takes at least one coin from *one* pile, but at most half of the coins that lie in it at that moment. From a pile with a single coin nothing can be taken any more. Whoever cannot move loses.

    The author of the flawed program below reasoned: "From a pile of a coins I can take up to a // 2. So it behaves like a Nim pile with a // 2 coins." The program was tested with piles of 2, 4, 8 and 10 coins and was always right.

    Give one legal input for which it names the wrong winner. Then write a correct program.
    """,
    input="First line `k`. Second line the pile sizes.",
    output="`first` if the player who starts wins with perfect play, otherwise `second`.",
    constraints="1 ≤ k ≤ 2·10^5, 1 ≤ size ≤ 10^18",
    samples=["2\n4 6\n", "2\n8 8\n"],
    tests=["1\n1\n", "1\n3\n", "1\n2\n", "2\n5 2\n", "2\n5 4\n", "3\n7 7 1\n", "3\n12 11 5\n", "2\n9 13\n", "4\n1 3 7 15\n", "3\n2 6 9\n", "2\n1000000000000000000 500000000000000000\n"],
    gen=gen_e11, n=12,
    flawed="""
    k = int(input())
    x = 0
    for a in map(int, input().split()):
        x ^= a // 2
    print("first" if x else "second")
    """,
    valid="""
    def problem():
        try:
            k = int(input())
            piles = list(map(int, input().split()))
        except (ValueError, EOFError):
            return "the format is wrong"
        if not 1 <= k <= 200000 or len(piles) != k:
            return "the second line needs exactly k sizes"
        if not all(1 <= a <= 10 ** 18 for a in piles):
            return "sizes are between 1 and 10^18"
        return ""

    text = problem()
    print("invalid: " + text if text else "valid")
    """,
    solution="""
    k = int(input())
    x = 0
    for a in map(int, input().split()):
        while a % 2:
            a //= 2
        x ^= a // 2
    print("first" if x else "second")
    """,
    oracle="""
    from functools import lru_cache
    k = int(input())
    piles = tuple(sorted(map(int, input().split())))

    @lru_cache(maxsize=None)
    def winning(position):
        for i, a in enumerate(position):
            for take in range(1, a // 2 + 1):
                if not winning(tuple(sorted(position[:i] + (a - take,) + position[i + 1:]))):
                    return True
        return False

    if k <= 3 and max(piles) <= 14:
        print("first" if winning(piles) else "second")
    else:
        limit = min(max(piles), 1500)
        table = [0, 0]
        for a in range(2, limit + 1):
            seen = set(table[a - a // 2:a])
            value = 0
            while value in seen:
                value += 1
            table.append(value)
        x = 0
        for a in piles:
            if a <= limit:
                x ^= table[a]
            else:
                # beyond the table: drop the final 0 1 1 ... 1 of the binary digits
                digits = bin(a)[2:].rstrip("1")
                x ^= int(digits[:-1] or "0", 2)
        print("first" if x else "second")
    """,
    wrong=[("treats odd piles as if one coin did not exist", """
    k = int(input())
    x = 0
    for a in map(int, input().split()):
        x ^= (a - a % 2) // 2 if a % 4 != 3 else 0
    print("first" if x else "second")
    """), ("looks only at how many piles still allow a move", """
    k = int(input())
    print("first" if sum(a > 1 for a in map(int, input().split())) % 2 else "second")
    """)],
    hints=[
        "In real Nim you can reach *every* smaller pile, also the empty one. Which piles can you reach here from 3 coins?",
        "Write down the values for the piles 1 to 7 with the rule of the smallest missing number. The even ones fit the author's idea. What about the odd ones?",
        "The values for 1 to 8 are 0, 1, 0, 2, 1, 3, 0, 4. Compare the values of 3, 5 and 7 with those of 1, 2 and 3.",
        "An even pile a has value a/2. An odd pile a has the same value as the pile (a − 1)/2.",
        "For each pile: as long as it is odd, replace it by its half, rounded down. The even number that remains (it may be 0) has half of itself as its value. XOR all values.",
        "`while a % 2: a //= 2` ends at 0 for sizes like 7 = 111 in binary, and then contributes 0.",
    ],
    proof="Let g(a) be the Grundy value of a pile. From a you reach the piles ⌈a/2⌉ … a − 1. Claim: g(2t) = t and g(2t + 1) = g(t). Check a = 1: no move, value 0 = g(0). Along with it we prove that the block of piles t … 2t − 1 has the values 0 … t − 1, each once. For t = 1 this is the value 0 of a single coin. Now let it hold for t. From 2t coins you reach exactly this block, so the smallest missing number is t, and g(2t) = t. From 2t + 1 coins you reach t + 1 … 2t. That is the block without pile t, but with pile 2t. Its values are 0 … t without g(t), so g(2t + 1) = g(t). The next block, t + 1 … 2t + 1, loses the value g(t) with pile t, gets it back with pile 2t + 1, and gains the value t. So it has the values 0 … t, each once, and the induction goes on. The whole table is a sum of games, so the XOR decides. The flawed program is wrong for every single pile of 3 or 7 coins.",
    complexity="O(k log size) time and O(1) extra memory. An odd number is halved at most 60 times.",
    failure="Testing only with even piles. The rule \"up to half\" removes small targets, and odd piles feel this most.",
    transfer_q="Now a move may take *at least* half of the pile, rounded up. Which values do the first piles have, and which simple number describes them?",
)


def gen_e12(rng, i):
    big = i >= 11
    n = [14, 15][i - 11] if big else rng.randint(2, 7)
    top = [4, 8, 15][i % 3]
    fees = [f"{rng.randint(0, top)} {rng.randint(0, top)}\n" for _ in range(n)]
    pairs = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1) if rng.random() < (0.25 if big else 0.55)]
    rng.shuffle(pairs)
    return f"{n} {len(pairs)}\n" + "".join(fees) + "".join(f"{a} {b} {rng.randint(1, top)}\n" for a, b in pairs)


exercise(
    id="B11-E12", slot="contrast", title="Stuck between two servers", family="b11-two-servers-local-search", skill="cut-duality", level=2650, minutes=60,
    statement="""
    A company splits `n` programs between two servers, X and Y. Program `i` costs `x_i` euros per day on server X and `y_i` on server Y. Some pairs of programs exchange data. If such a pair `i j` runs on different servers, the transfer costs `c` euros per day. On the same server it is free.

    The flawed program below puts each program on its cheaper server first. Then it moves single programs to the other server as long as such a move lowers the total cost. It stops when no single move helps, and claims that this is the lowest cost.

    Give one legal input for which this claim is false. Then write a program that always finds the lowest cost.
    """,
    input="First line `n` and `m`. Then `n` lines `x_i y_i`. Then `m` lines `i j c`. No pair appears twice.",
    output="The lowest total cost per day.",
    constraints="1 ≤ n ≤ 300, 0 ≤ m ≤ 3000, 0 ≤ x_i, y_i ≤ 10^6, 1 ≤ c ≤ 10^6, i ≠ j",
    samples=["3 2\n1 6\n5 2\n4 4\n1 2 3\n2 3 2\n"],
    tests=["1 0\n5 3\n", "2 1\n0 1\n5 0\n1 2 10\n", "2 1\n3 3\n3 3\n1 2 1\n", "4 3\n0 9\n4 3\n4 3\n4 3\n2 3 20\n3 4 20\n1 2 1\n", "4 4\n10 0\n0 3\n0 3\n10 0\n1 2 9\n2 3 9\n3 4 9\n1 4 1\n", "3 3\n2 0\n2 0\n0 5\n1 2 7\n2 3 4\n1 3 4\n"],
    gen=gen_e12, n=13,
    flawed="""
    n, m = map(int, input().split())
    fee = [tuple(map(int, input().split())) for _ in range(n)]
    linked = [[] for _ in range(n)]
    for _ in range(m):
        i, j, c = map(int, input().split())
        linked[i - 1].append((j - 1, c))
        linked[j - 1].append((i - 1, c))
    side = [int(y < x) for x, y in fee]

    def change(i):
        extra = fee[i][1 - side[i]] - fee[i][side[i]]
        for j, c in linked[i]:
            extra += c if side[j] == side[i] else -c
        return extra

    improved = True
    while improved:
        improved = False
        for i in range(n):
            if change(i) < 0:
                side[i] = 1 - side[i]
                improved = True
    total = sum(fee[i][side[i]] for i in range(n))
    total += sum(c for i in range(n) for j, c in linked[i] if i < j and side[i] != side[j])
    print(total)
    """,
    valid="""
    def problem():
        try:
            n, m = map(int, input().split())
            if not (1 <= n <= 300 and 0 <= m <= 3000):
                return "n must be 1 to 300, m 0 to 3000"
            for _ in range(n):
                x, y = map(int, input().split())
                if not (0 <= x <= 10 ** 6 and 0 <= y <= 10 ** 6):
                    return "costs must be between 0 and 10^6"
            seen = set()
            for _ in range(m):
                i, j, c = map(int, input().split())
                pair = (min(i, j), max(i, j))
                if not (1 <= pair[0] < pair[1] <= n) or not 1 <= c <= 10 ** 6:
                    return "a pair needs two different programs and a cost from 1 to 10^6"
                if pair in seen:
                    return "a pair appears twice"
                seen.add(pair)
            return ""
        except (ValueError, EOFError):
            return "the format is wrong"

    text = problem()
    print("invalid: " + text if text else "valid")
    """,
    solution="""
    import sys
    from collections import deque

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        s, t = 0, n + 1
        out = [[] for _ in range(n + 2)]
        to, room = [], []

        def link(a, b, forward, backward):
            out[a].append(len(to))
            to.append(b)
            room.append(forward)
            out[b].append(len(to))
            to.append(a)
            room.append(backward)

        cost = 0
        for i in range(1, n + 1):
            x, y = data[2 * i], data[2 * i + 1]
            both = min(x, y)
            cost += both
            link(s, i, y - both, 0)
            link(i, t, x - both, 0)
        for j in range(2 + 2 * n, 2 + 2 * n + 3 * m, 3):
            link(data[j], data[j + 1], data[j + 2], data[j + 2])

        while True:
            level = [-1] * (n + 2)
            level[s] = 0
            queue = deque([s])
            while queue:
                v = queue.popleft()
                for e in out[v]:
                    if room[e] and level[to[e]] < 0:
                        level[to[e]] = level[v] + 1
                        queue.append(to[e])
            if level[t] < 0:
                print(cost)
                return
            tried = [0] * (n + 2)
            path, v = [], s
            while True:
                if v == t:
                    push = min(room[e] for e in path)
                    cost += push
                    for e in path:
                        room[e] -= push
                        room[e ^ 1] += push
                    path, v = [], s
                elif tried[v] < len(out[v]):
                    e = out[v][tried[v]]
                    if room[e] and level[to[e]] == level[v] + 1:
                        path.append(e)
                        v = to[e]
                    else:
                        tried[v] += 1
                elif path:
                    v = to[path.pop() ^ 1]
                    tried[v] += 1
                else:
                    break

    main()
    """,
    oracle="""
    n, m = map(int, input().split())
    fee = [tuple(map(int, input().split())) for _ in range(n)]
    earlier = [[] for _ in range(n)]
    for _ in range(m):
        i, j, c = map(int, input().split())
        earlier[max(i, j) - 1].append((min(i, j) - 1, c))
    # cost[p] = total cost of the first i programs if bit k of p tells the server of program k
    cost = [0]
    for i in range(n):
        new = []
        for server in (0, 1):
            for p, before in enumerate(cost):
                new.append(before + fee[i][server] + sum(c for k, c in earlier[i] if (p >> k & 1) != server))
        cost = new
    print(min(cost))
    """,
    wrong=[("puts everything on one server or each program on its cheaper one", """
    n, m = map(int, input().split())
    fee = [tuple(map(int, input().split())) for _ in range(n)]
    split = sum(map(min, fee))
    for _ in range(m):
        i, j, c = map(int, input().split())
        if (fee[i - 1][0] <= fee[i - 1][1]) != (fee[j - 1][0] <= fee[j - 1][1]):
            split += c
    print(min(split, sum(f[0] for f in fee), sum(f[1] for f in fee)))
    """), ("moves single programs and pairs", """
    n, m = map(int, input().split())
    fee = [tuple(map(int, input().split())) for _ in range(n)]
    pairs = [tuple(map(int, input().split())) for _ in range(m)]
    side = [int(y < x) for x, y in fee]
    def total():
        return sum(fee[i][side[i]] for i in range(n)) + sum(c for i, j, c in pairs if side[i - 1] != side[j - 1])
    groups = [[i] for i in range(n)] + [[i - 1, j - 1] for i, j, c in pairs]
    best, improved = total(), True
    while improved:
        improved = False
        for g in groups:
            for i in g:
                side[i] ^= 1
            now = total()
            if now < best:
                best, improved = now, True
            else:
                for i in g:
                    side[i] ^= 1
    print(best)
    """)],
    hints=[
        "When does it cost more to move one program alone, although moving two programs together would pay off?",
        "Take two programs with an expensive link that start on different servers. The first move brings them together, perhaps on the wrong server. What would it cost now to move one of them back?",
        "For a proof that a cost cannot be improved, single moves are not enough. You need a lower bound for *all* splits at once.",
        "Every split into two sides is a cut in a network with one node per program. The two running costs and the transfer costs can be edges.",
        "Source side = server X. Edge source → i with capacity y_i (paid if i is on Y), edge i → sink with x_i (paid if i is on X), and between i and j an edge with capacity c in both directions. The minimum cut is the answer.",
        "Take min(x_i, y_i) out first and add it to the result. Then each program has only one edge to the source or the sink, and the flow is smaller.",
    ],
    proof="Put the programs on X on the source side. The cut then contains source → i for each program on Y, which costs y_i, and i → sink for each program on X, which costs x_i. For a pair on different servers it contains exactly one of the two directions, the one from the source side to the sink side, which costs c. So the capacity of the cut equals the cost of the split, and every split is a cut. A maximum flow gives the minimum. The flow is also the lower bound that the flawed program lacks. A counterexample for it needs only two programs. Program 1 costs 1 on X and 0 on Y, program 2 costs 0 on both, and the link costs 2. The start is program 1 on Y and program 2 on X, with cost 2. The search moves program 1 to X, which lowers the cost to 1. Now every single move adds 2 for the link and saves at most 1, so it stops. With both programs on Y the cost is 0.",
    complexity="One maximum flow on n + 2 nodes and 2n + m edges, with Dinic's algorithm O(n² (n + m)) at worst and much faster in practice.",
    failure="Adding moves of two programs to repair the search. Then a group of three linked programs can be stuck.",
    transfer_q="There are now three servers with different costs. Which part of the model breaks? What can you still say about the best split if each server is compared with the union of the two others?",
)

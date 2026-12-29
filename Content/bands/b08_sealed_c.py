from authoring import exercise


def gen_e21(rng, i):
    a, b = rng.randint(0, [30, 150, 700][i % 3]), rng.randint(0, [30, 150, 300][i % 3])
    return f"{a} {b} {rng.choice([1, 2, 3, 7, 10, 11, rng.randint(1, 60)])}\n"


exercise(
    id="B08-E21", slot="transfer", title="Sums without a carry", family="b08-carry-free-pairs", skill="digit-dp", level=2140, minutes=50,
    statement="""
    A teacher collects addition problems for beginners. A problem is a pair (a, b) with 0 ≤ a ≤ `A` and 0 ≤ b ≤ `B`. It is suitable if

    - no column produces a carry when a and b are added in the usual written way, and
    - the result a + b is a multiple of `m`.

    The pairs (12, 30) and (30, 12) are different problems. How many suitable problems are there?
    """,
    input="Three integers `A B m`.", output="The number of suitable pairs.",
    constraints="0 ≤ A, B ≤ 10^15, 1 ≤ m ≤ 60",
    samples=["10 5 5\n", "9 9 1\n"],
    tests=["0 0 7\n", "0 100 7\n", "99 99 11\n", "19 91 10\n", "100000 3 7\n", "3 100000 12\n", "999999999999999 999999999999999 1\n",
           "999999999999999 999999999999999 9\n", "999999999999 999999999999 3\n", "1000 100 1\n"],
    gen=gen_e21, n=13,
    solution="""
    def main():
        A, B, m = map(int, input().split())
        size = max(len(str(A)), len(str(B)))
        da, db = [int(c) for c in str(A).zfill(size)], [int(c) for c in str(B).zfill(size)]
        # ways[ta][tb][r]: beginnings with remainder r; ta / tb say whether a / b still equals its limit's beginning
        ways = [[[0] * m for _ in range(2)] for _ in range(2)]
        ways[1][1][0] = 1
        for la, lb in zip(da, db):
            nxt = [[[0] * m for _ in range(2)] for _ in range(2)]
            for ta in range(2):
                for tb in range(2):
                    # moves[(new ta, new tb)][digit sum] = number of digit pairs
                    moves = {}
                    for x in range((la if ta else 9) + 1):
                        for y in range(min(lb if tb else 9, 9 - x) + 1):
                            key = (int(ta and x == la), int(tb and y == lb))
                            moves.setdefault(key, [0] * 10)[x + y] += 1
                    for r, w in enumerate(ways[ta][tb]):
                        if w:
                            for (na, nb), count in moves.items():
                                row = nxt[na][nb]
                                for total, c in enumerate(count):
                                    if c:
                                        row[(10 * r + total) % m] += w * c
            ways = nxt
        print(sum(ways[ta][tb][0] for ta in range(2) for tb in range(2)))

    main()
    """,
    oracle="""
    A, B, m = map(int, input().split())
    if A == B and A > 10 ** 6:
        # 9...9 twice: columns are free, a column sum t has t + 1 digit pairs; for m in 1, 3, 9 use the digit sum
        assert set(str(A)) == {"9"} and m in (1, 3, 9)
        rest = {0: 1}
        for _ in str(A):
            after = {}
            for r, w in rest.items():
                for t in range(10):
                    k = (r + t) % m
                    after[k] = after.get(k, 0) + w * (t + 1)
            rest = after
        print(rest[0])
    else:
        def carry(a, b):
            while a and b:
                if a % 10 + b % 10 > 9:
                    return True
                a, b = a // 10, b // 10
            return False
        print(sum(not carry(a, b) for a in range(A + 1) for b in range(-a % m, B + 1, m)))
    """,
    wrong=[("limits both numbers with one common flag", """
    from functools import cache
    A, B, m = map(int, input().split())
    n = max(len(str(A)), len(str(B)))
    p, q = str(A).zfill(n), str(B).zfill(n)
    @cache
    def go(i, r, t):
        if i == n:
            return int(r == 0)
        s = 0
        for x in range((int(p[i]) if t else 9) + 1):
            for y in range(min(int(q[i]) if t else 9, 9 - x) + 1):
                s += go(i + 1, (10 * r + x + y) % m, t and x == int(p[i]) and y == int(q[i]))
        return s
    print(go(0, 0, True))
    """), ("tests the digit sum instead of the value for divisibility", """
    from functools import cache
    A, B, m = map(int, input().split())
    n = max(len(str(A)), len(str(B)))
    p, q = str(A).zfill(n), str(B).zfill(n)
    @cache
    def go(i, r, a, b):
        if i == n:
            return int(r == 0)
        s = 0
        for x in range((int(p[i]) if a else 9) + 1):
            for y in range(min(int(q[i]) if b else 9, 9 - x) + 1):
                s += go(i + 1, (r + x + y) % m, a and x == int(p[i]), b and y == int(q[i]))
        return s
    print(go(0, 0, True, True))
    """), ("allows carries", """
    A, B, m = map(int, input().split())
    q, r = divmod(A + 1, m)
    def upto(n, r):
        return (n - r) // m + 1 if n >= r else 0
    print(sum(upto(A, r) * upto(B, -r % m) for r in range(m)))
    """)],
    hints=[
        "No carry means: in every column the two digits add up to at most 9. What are the digits of a + b then?",
        "Second sample: a and b have one digit. For a = 0 there are 10 choices for b, for a = 1 there are 9, and so on. 10 + 9 + … + 1 = 55.",
        "Choose the digits of a and b column by column from the left, at the same time. What does the rest of the columns need to know about the beginning?",
        "Three facts: the remainder of (beginning of a + beginning of b) modulo m, whether a still equals the beginning of A, and whether b still equals the beginning of B. These are two separate yes/no facts.",
        "For each column try all digit pairs x + y ≤ 9 that respect both limits. The remainder becomes (10·r + x + y) mod m. Each limit stays active only if its own digit is the largest allowed one.",
        "Write A and B with the same number of digits, padded with zeros in front. Group the at most 55 digit pairs by their sum before you combine them with the m remainders.",
    ],
    proof="""
    Written with equally many digits, a pair (a, b) is a sequence of digit pairs, one for each column. It is carry-free exactly when every column sum is at most 9, and then the column sums are the digits of a + b. So the remainder of the beginning follows r → 10r + x + y. The numbers a ≤ A are those whose digits equal A's up to some column, are smaller there and free afterwards, or equal A completely. The flag for a describes this, and the same holds for b independently of a, since the first difference may be in different columns. Two beginnings with equal remainder and equal flags allow the same continuations with the same outcome, so they can be counted together. At the end the pairs with remainder 0 are counted, whatever the flags are.
    """,
    complexity="16 columns · 4 flag pairs · m remainders · at most 10 column sums per new flag pair, below 160,000 steps for m = 60. The count is at most 55¹⁵·4 ≈ 5·10²⁶, which needs 128-bit integers in C++ and Rust.",
    failure="Using a single flag for both limits. As soon as a becomes smaller than A, b would also be treated as free and could exceed B.",
    transfer_q="Count the pairs with exactly one carry instead of none. From which side would you process the columns, and what changes in the state?",
)


def gen_e22(rng, i):
    w = rng.randint(1, 3 + i % 4)
    n = rng.randint(1, min(2 ** w, 11))
    codes = rng.sample(range(2 ** w), n)
    return f"{n} {w}\n" + "".join(f"{c:0{w}b}\n" for c in codes)


exercise(
    id="B08-E22", slot="reserve", title="One slip apart", family="b08-no-single-bit-neighbours", skill="bipartite-matching", level=2110, minutes=45,
    statement="""
    A warehouse labels boxes with codes of `w` signs, each 0 or 1. Workers sometimes misread one sign. If two codes in use differ in exactly one position, such a slip can turn one box into the other.

    You have a list of `n` different codes. Pick as many of them as possible, so that no two picked codes differ in exactly one position. How many can you pick?
    """,
    input="First line `n w`. Then `n` lines with one code of `w` signs each.", output="The largest possible number of picked codes.",
    constraints="1 ≤ n ≤ 1000, 1 ≤ w ≤ 16, all codes different",
    samples=["4 2\n00\n01\n10\n11\n", "4 3\n000\n001\n011\n111\n"],
    tests=["1 1\n0\n", "2 1\n0\n1\n", "3 2\n00\n01\n10\n", "5 4\n0000\n0001\n0010\n0100\n1000\n", "7 3\n001\n010\n100\n111\n000\n110\n101\n",
           "6 5\n00000\n00001\n00011\n00111\n01111\n11111\n", "6 5\n00000\n00001\n00010\n11111\n11110\n11101\n", "8 4\n0000\n0001\n0010\n1100\n1101\n1110\n0111\n1011\n",
           "9 4\n0000\n0001\n0011\n0010\n0110\n0111\n0101\n0100\n1100\n"],
    gen=gen_e22, n=14,
    solution="""
    def main():
        n, w = map(int, input().split())
        codes = {int(input(), 2) for _ in range(n)}
        near = {c: [c ^ 1 << b for b in range(w) if c ^ 1 << b in codes] for c in codes if c.bit_count() % 2}
        taken_by, uses = {}, {}

        def extend(start):
            came = {}
            queue = [start]
            for odd in queue:
                for even in near[odd]:
                    if even in came:
                        continue
                    came[even] = odd
                    if even in taken_by:
                        queue.append(taken_by[even])
                        continue
                    while even is not None:
                        odd = came[even]
                        previous = uses.get(odd)
                        taken_by[even], uses[odd] = odd, even
                        even = previous
                    return True
            return False

        print(n - sum(extend(c) for c in near))

    main()
    """,
    oracle="""
    n, w = map(int, input().split())
    codes = [input().strip() for _ in range(n)]
    bad = [0] * n
    for i in range(n):
        for j in range(n):
            if sum(a != b for a, b in zip(codes[i], codes[j])) == 1:
                bad[i] |= 1 << j
    def most(left):
        if not left:
            return 0
        i = left.bit_length() - 1
        rest = left ^ 1 << i
        if not bad[i] & rest:
            return 1 + most(rest)
        return max(1 + most(rest & ~bad[i]), most(rest))
    print(most((1 << n) - 1))
    """,
    wrong=[("takes all codes with an even or all with an odd number of ones", """
    n, w = map(int, input().split())
    odd = sum(input().count("1") % 2 for _ in range(n))
    print(max(odd, n - odd))
    """), ("goes through the list and takes whatever still fits", """
    n, w = map(int, input().split())
    kept = []
    for _ in range(n):
        c = int(input(), 2)
        if all(bin(c ^ k).count("1") != 1 for k in kept):
            kept.append(c)
    print(len(kept))
    """), ("removes one code for each conflicting pair", """
    n, w = map(int, input().split())
    c = [int(input(), 2) for _ in range(n)]
    print(n - sum(bin(c[i] ^ c[j]).count("1") == 1 for i in range(n) for j in range(i)))
    """)],
    hints=[
        "Turn the question around: how many codes must you leave out at least, so that no conflicting pair remains?",
        "Second sample: 000 – 001 – 011 – 111 is a chain of conflicts. You can keep two of them, for example 000 and 011.",
        "Count the ones in two codes that differ in exactly one position. What do you notice? So between which two groups are all conflicts?",
        "Codes with an odd number of ones on one side, even on the other. If you find many conflicting pairs without a common code, each of them forces you to leave out one code.",
        "Find the largest number of conflicting pairs that share no code. On such a two-sided graph, leaving out exactly that many codes is enough. So the answer is n minus this number.",
        "For each odd code c, its possible partners are `c ^ (1 << b)` that occur in the set. Search for alternating chains from each odd code.",
    ],
    proof="""
    Flipping one sign changes the number of ones by one, so every conflict joins an odd code and an even code. Let M be a largest set of conflicts without a common code, found by the chain search. From each pair of M at least one code must be left out, so at most n − |M| codes can be picked. This number is reached: start at the odd codes without a partner and follow alternating chains. Leave out the odd codes that are *not* reached and the even codes that *are* reached. Every conflict loses at least one of its codes, since a reached odd code makes all its even neighbours reached. Every left-out code has a partner in M, because an unreached odd code is not free and a reached even code without a partner would give an augmenting chain. No pair of M loses both codes, because an even code that is reached passes the chain on to its partner. So exactly |M| codes are left out.
    """,
    complexity="At most 500 codes on the smaller side matter, each with up to 16 conflicts. The search costs O(n · n·w) = 1.6·10⁷ steps in the worst case and usually far fewer. Memory O(n·w).",
    failure="Keeping the larger of the two groups. For 00000, 00001, 00010, 11111, 11110 and 11101 both groups have 3 codes, but 00001, 00010, 11110 and 11101 can be picked together.",
    transfer_q="Now each code has a value, and you want the largest total value of the picked codes. Why does counting pairs no longer work, and what replaces it?",
)


def gen_e23(rng, i):
    q = rng.randint(5, 16)
    top = [12, 40, 210][i % 3]
    here, out = [], []
    for t in range(q):
        kind = "?" if t == q - 1 else rng.choice("+++-??")
        if kind == "-" and not here:
            kind = "+"
        if kind == "+":
            here.append(rng.randint(1, top))
            out.append(f"+ {here[-1]}\n")
        elif kind == "-":
            out.append(f"- {here.pop(rng.randrange(len(here)))}\n")
        else:
            out.append(f"? {rng.randint(1, top)}\n")
    return f"{q}\n" + "".join(out)


exercise(
    id="B08-E23", slot="reserve", title="Wheels that wear evenly", family="b08-coprime-stock-queries", skill="inclusion-exclusion", level=2120, minutes=45,
    statement="""
    A pair of gear wheels wears evenly if the tooth numbers have no common divisor greater than 1. Then every tooth of one wheel meets every tooth of the other.

    A workshop keeps a stock of wheels. It starts empty. Handle `q` events:

    - `+ t`: a wheel with t teeth is put into the stock. There may be several with the same number.
    - `- t`: one wheel with t teeth is taken out. The stock is guaranteed to contain one.
    - `? t`: a customer has a wheel with t teeth. How many wheels in the stock wear evenly with it?
    """,
    input="First line `q`. Then `q` events, one per line. At least one is a `?`.", output="One line per `?`: the number of suitable wheels in the stock.",
    constraints="1 ≤ q ≤ 100,000, 1 ≤ t ≤ 10^6",
    samples=["6\n+ 6\n+ 35\n+ 4\n? 10\n- 35\n? 9\n"],
    tests=["1\n? 5\n", "3\n+ 1\n? 1\n? 12\n", "5\n+ 7\n+ 7\n? 7\n- 7\n? 14\n", "4\n+ 510510\n+ 19\n? 510510\n? 323\n", "5\n+ 999983\n+ 999983\n? 999983\n? 1000000\n? 1\n",
           "6\n+ 12\n+ 18\n? 6\n? 25\n- 12\n? 35\n",
           "400\n" + "".join(f"+ {(x * x * 37 + 11 * x) % 9973 + 1}\n" for x in range(250)) + "".join(f"- {(x * x * 37 + 11 * x) % 9973 + 1}\n" for x in range(0, 100, 2)) + "".join(f"? {(x * 6469 + 30) % 30030 + 1}\n" for x in range(100))],
    gen=gen_e23, n=13,
    solution="""
    import sys

    def main():
        data = sys.stdin.read().split()
        small = [p for p in range(2, 1000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
        known = {}

        def signed_divisors(t):
            # all products of different primes of t; the sign is + for an even number of primes
            if t not in known:
                rest, out = t, [(1, 1)]
                for p in small:
                    if p * p > rest:
                        break
                    if rest % p == 0:
                        while rest % p == 0:
                            rest //= p
                        out += [(d * p, -s) for d, s in out]
                if rest > 1:
                    out += [(d * rest, -s) for d, s in out]
                known[t] = out
            return known[t]

        multiples = {}               # multiples[d]: wheels in the stock whose tooth number is divisible by d
        answers = []
        for i in range(1, len(data), 2):
            kind, parts = data[i], signed_divisors(int(data[i + 1]))
            if kind == "?":
                answers.append(sum(s * multiples.get(d, 0) for d, s in parts))
            else:
                change = 1 if kind == "+" else -1
                for d, _ in parts:
                    multiples[d] = multiples.get(d, 0) + change
        print("\\n".join(map(str, answers)))

    main()
    """,
    oracle="""
    from math import gcd
    stock = []
    for _ in range(int(input())):
        kind, t = input().split()
        t = int(t)
        if kind == "+":
            stock.append(t)
        elif kind == "-":
            stock.remove(t)
        else:
            print(sum(gcd(t, x) == 1 for x in stock))
    """,
    wrong=[("subtracts the multiples of each prime and nothing else", """
    stock = []
    for _ in range(int(input())):
        kind, t = input().split()
        t = int(t)
        if kind == "+":
            stock.append(t)
        elif kind == "-":
            stock.remove(t)
        else:
            primes = [p for p in range(2, t + 1) if t % p == 0 and all(p % d for d in range(2, int(p ** 0.5) + 1))] if t < 2000 else []
            print(len(stock) - sum(x % p == 0 for x in stock for p in primes))
    """), ("treats equal wheels as one", """
    from math import gcd
    stock = set()
    for _ in range(int(input())):
        kind, t = input().split()
        t = int(t)
        if kind == "+":
            stock.add(t)
        elif kind == "-":
            stock.discard(t)
        else:
            print(sum(gcd(t, x) == 1 for x in stock))
    """), ("accepts a wheel if neither number divides the other", """
    stock = []
    for _ in range(int(input())):
        kind, t = input().split()
        t = int(t)
        if kind == "+":
            stock.append(t)
        elif kind == "-":
            stock.remove(t)
        else:
            print(sum(x == 1 or t == 1 or (t % x != 0 and x % t != 0) for x in stock))
    """)],
    hints=[
        "What should a customer wheel with 1 tooth get as the answer? What about two wheels with 7 teeth each?",
        "The customer has 10 = 2 · 5. Wheels divisible by 2 are bad, and so are wheels divisible by 5. A wheel with 20 teeth is in both groups.",
        "Suppose you always knew how many wheels in the stock are divisible by d. How could you compute the answer for 10 from the values for d = 1, 2, 5 and 10?",
        "Keep a counter for each d. A wheel is only ever asked about through products of different primes, so it touches at most 2⁷ = 128 counters: a number up to 10⁶ has at most 7 different primes.",
        "`+` and `-` change the counters for all products of different primes of t. `?` adds the counters for products with an even number of primes and subtracts those with an odd number.",
        "Build the list of products step by step: start with (1, +1). For each prime p append (d·p, −sign) for all entries that exist so far.",
    ],
    proof="""
    Let p₁ … pₖ be the different primes of the customer's number t. A wheel x has a common divisor with t exactly when some pᵢ divides x. For a set of these primes with product d, the wheels divisible by all of them are those divisible by d, because different primes have no common factor. If exactly j of the primes divide x, the signed sum counts x exactly Σ C(j, s)·(−1)ˢ = (1 − 1)ʲ times: once for j = 0, never otherwise. So the query returns the number of wheels without a common divisor. The counter of d must be the number of wheels divisible by d. A wheel changes exactly the counters of the products of its own different primes, and every d in a query is such a product for every x it divides.
    """,
    complexity="Factorising by the 168 primes below 1000 costs at most 168 steps for each different number. Each event touches at most 128 counters, so about 1.3·10⁷ counter steps for q = 100,000. Memory grows with the number of touched products, at most 10⁶.",
    failure="Comparing the customer's wheel with every wheel in the stock. With 50,000 wheels and 50,000 questions that is 2.5·10⁹ gcd computations.",
    transfer_q="The question changes to: how many wheels have a greatest common divisor of *exactly* g with t? How do you reduce it to the same counters?",
)


def gen_e24(rng, i):
    n, q = rng.randint(1, 10), rng.randint(3, 10)
    out = [f"{n} {q}\n", "".join(rng.choice("()") for _ in range(n)) + "\n"]
    for t in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        out.append(f"{'?' if t == q - 1 or rng.random() < 0.5 else 'F'} {l} {r}\n")
    return "".join(out)


exercise(
    id="B08-E24", slot="reserve", title="Turned around by mistake", family="b08-flip-bracket-ranges", skill="lazy-propagation", level=2160, minutes=55,
    statement="""
    A long line of `n` round brackets is stored in an editor. A row of brackets is *balanced* if it can be emptied by removing neighbouring pairs `()` again and again. The empty row is balanced.

    Two kinds of commands arrive:

    - `F l r`: turn every bracket from position l to r around, so `(` becomes `)` and `)` becomes `(`. The order stays the same.
    - `? l r`: look only at the piece from l to r. How many brackets must be deleted from it at least, so that the rest is balanced? This does not change the line.
    """,
    input="First line `n q`. Second line the brackets. Then `q` commands. At least one is a `?`.", output="One line per `?`: the smallest number of deletions.",
    constraints="1 ≤ n, q ≤ 100,000, 1 ≤ l ≤ r ≤ n",
    samples=["6 5\n(()))(\n? 1 6\nF 5 6\n? 1 6\nF 1 6\n? 2 5\n"],
    tests=["1 3\n(\n? 1 1\nF 1 1\n? 1 1\n", "4 4\n()()\nF 1 4\n? 1 4\nF 2 3\n? 1 4\n", "8 6\n((((((((\nF 5 8\n? 1 8\nF 1 8\n? 1 8\nF 3 6\n? 2 7\n",
           "7 5\n)))((((\n? 1 7\nF 1 7\n? 1 7\nF 4 4\n? 3 5\n",
           "500 200\n" + "".join("()"[(x * x // 7 + x) % 2] for x in range(500)) + "\n" + "".join(f"{'F?'[t % 2]} {(l := (t * 97) % 400 + 1)} {l + (t * 53) % (501 - l)}\n" for t in range(200))],
    gen=gen_e24, n=14,
    solution="""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, q = int(data[0]), int(data[1])
        text = data[2]
        size = 1
        while size < n:
            size *= 2
        # height = opened minus closed; low / high = smallest / largest height of a beginning, the empty one included
        height, low, high = [0] * (2 * size), [0] * (2 * size), [0] * (2 * size)
        turned = [False] * (2 * size)
        for i, c in enumerate(text):
            h = 1 if c == "(" else -1
            height[size + i], low[size + i], high[size + i] = h, min(h, 0), max(h, 0)

        def join(v):
            a, b = 2 * v, 2 * v + 1
            height[v] = height[a] + height[b]
            low[v] = min(low[a], height[a] + low[b])
            high[v] = max(high[a], height[a] + high[b])

        def turn(v):
            height[v] = -height[v]
            low[v], high[v] = -high[v], -low[v]
            turned[v] = not turned[v]

        def push(v):
            if turned[v]:
                turn(2 * v)
                turn(2 * v + 1)
                turned[v] = False

        for v in range(size - 1, 0, -1):
            join(v)

        def flip(v, lo, hi, l, r):
            if r < lo or hi < l:
                return
            if l <= lo and hi <= r:
                turn(v)
                return
            push(v)
            mid = (lo + hi) // 2
            flip(2 * v, lo, mid, l, r)
            flip(2 * v + 1, mid + 1, hi, l, r)
            join(v)

        def walk(v, lo, hi, l, r, before, lowest):
            # returns height and lowest beginning of the piece after adding this node's part
            if r < lo or hi < l:
                return before, lowest
            if l <= lo and hi <= r:
                return before + height[v], min(lowest, before + low[v])
            push(v)
            mid = (lo + hi) // 2
            before, lowest = walk(2 * v, lo, mid, l, r, before, lowest)
            return walk(2 * v + 1, mid + 1, hi, l, r, before, lowest)

        out = []
        for i in range(3, 3 + 3 * q, 3):
            l, r = int(data[i + 1]) - 1, int(data[i + 2]) - 1
            if data[i] == "F":
                flip(1, 0, size - 1, l, r)
            else:
                end, lowest = walk(1, 0, size - 1, l, r, 0, 0)
                out.append(-lowest + (end - lowest))
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    s = list(input().strip())
    for _ in range(q):
        kind, l, r = input().split()
        l, r = int(l) - 1, int(r)
        if kind == "F":
            for i in range(l, r):
                s[i] = ")" if s[i] == "(" else "("
        else:
            stack = []
            for c in s[l:r]:
                if c == ")" and stack and stack[-1] == "(":
                    stack.pop()
                else:
                    stack.append(c)
            print(len(stack))
    """,
    wrong=[("only compares the numbers of opening and closing brackets", """
    n, q = map(int, input().split())
    s = [1 if c == "(" else -1 for c in input().strip()]
    for _ in range(q):
        kind, l, r = input().split()
        l, r = int(l) - 1, int(r)
        if kind == "F":
            s[l:r] = [-x for x in s[l:r]]
        else:
            print(abs(sum(s[l:r])))
    """), ("negates the lowest height when a block is turned", """
    n, q = map(int, input().split())
    text = input().strip()
    K = 2
    h = [1 if c == "(" else -1 for c in text]
    def summary(b):
        a = low = 0
        for x in b:
            a += x
            low = min(low, a)
        return a, low
    blocks = [h[i:i + K] for i in range(0, n, K)]
    info = [summary(b) for b in blocks]
    for _ in range(q):
        kind, l, r = input().split()
        l, r = int(l) - 1, int(r)
        a = low = 0
        for b in range(len(blocks)):
            s, e = b * K, b * K + len(blocks[b])
            if e <= l or r <= s:
                continue
            if l <= s and e <= r:
                if kind == "F":
                    blocks[b] = [-x for x in blocks[b]]
                    info[b] = (-info[b][0], min(0, -info[b][1]))
                else:
                    low = min(low, a + info[b][1])
                    a += info[b][0]
            else:
                for i in range(max(s, l), min(e, r)):
                    if kind == "F":
                        blocks[b][i - s] *= -1
                    else:
                        a += blocks[b][i - s]
                        low = min(low, a)
                if kind == "F":
                    info[b] = summary(blocks[b])
        if kind == "?":
            print(a - 2 * low)
    """)],
    hints=[
        "First solve a single question without turns. Which brackets of a piece can never find a partner?",
        "Walk through `)))((` and count +1 for `(` and −1 for `)`. The lowest height is −3 and the final height is −1. Three closing and two opening brackets have no partner.",
        "Answer = (−lowest) + (final − lowest), where the lowest height includes the start 0. So each block needs its total height and its lowest height. What does turning do to these two?",
        "After turning, all heights change their sign. The lowest height becomes minus the *highest* one. So store the highest height as well.",
        "A node stores height, low, high and a mark “children still have to be turned”. Turning a node: height → −height, (low, high) → (−high, −low), and the mark changes its state. Two marks cancel each other.",
        "Joining two halves: `low = min(low_left, height_left + low_right)`, and the same with max for `high`. In a question, go through the pieces from left to right and carry the height so far.",
    ],
    proof="""
    In a piece, let the height count opened minus closed brackets, starting at 0. If the lowest height is −c, at least c closing brackets have no partner, since each new minimum below 0 is reached by one of them. After deleting these c brackets the height never becomes negative and ends at final + c. That many opening brackets have no partner. Everything else can be paired, so final + 2c deletions are enough, and both groups are necessary. The formulas for joining two halves follow because the beginnings of the whole are the beginnings of the left half, or the whole left half plus a beginning of the right one. Turning a block negates every height of a beginning, so the minimum becomes minus the maximum and vice versa. Turning twice restores the block, so pending marks combine by exclusive or, and a mark commutes with going down.
    """,
    complexity="O(n + q log n) time and O(n) memory. Heights stay between −n and n.",
    failure="Storing only the lowest height. After a turn the lowest height depends on the old highest height, which can no longer be computed.",
    transfer_q="`F l r` now also reverses the order of the brackets in the range, as if the piece were rotated by 180 degrees. Which stored numbers change, and why can a segment tree over positions no longer do it alone?",
)

from authoring import lesson


def at(code, piece, nth=1):
    """Line number of the nth line of `code` that contains `piece`."""
    hits = [i for i, l in enumerate(code.strip("\n").split("\n"), 1) if piece in l]
    return hits[nth - 1]


C5 = """
def lower_envelope(lines):
    hull = []
    for m3, b3 in sorted(lines, key=lambda line: (-line[0], line[1])):
        if hull and hull[-1][0] == m3:
            continue
        while len(hull) >= 2:
            (m1, b1), (m2, b2) = hull[-2], hull[-1]
            if (b3 - b1) * (m1 - m2) <= (b2 - b1) * (m1 - m3):
                hull.pop()
            else:
                break
        hull.append((m3, b3))
    return hull

def cheapest(hull, x):
    lo, hi = 0, len(hull) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        m1, b1 = hull[mid]
        m2, b2 = hull[mid + 1]
        if m1 * x + b1 <= m2 * x + b2:
            hi = mid
        else:
            lo = mid + 1
    m, b = hull[lo]
    return m * x + b

tariffs = [(5, 0), (1, 14), (3, 5), (2, 6)]
for offer in (tariffs, tariffs + [(0, 7)]):
    hull = lower_envelope(offer)
    print("useful tariffs:", hull)
    for x in [1, 2, 3, 9]:
        print(f"  {x} units cost {cheapest(hull, x)}")
"""

lesson(
    id="B10-L05", title="Keep only the lines that ever win", skill="hull-optimization", minutes=40,
    objective="Maintain the lower envelope of a set of lines, answer minimum queries on it, and recognise the products in a recurrence that make it applicable.",
    retrieve=("A DP says dp[i] = min over j < i of (dp[j] + cost(j, i)). What does it cost to evaluate it directly?",
              "O(n²). Every i looks at every earlier j."),
    first="""
    Four phone tariffs. Each has a price per unit and a fixed fee: A = 5 per unit with no fee, D = 3 per unit with fee 5, B = 2 per unit with fee 6, C = 1 per unit with fee 14.

    | Units | A | D | B | C |
    |---|---|---|---|---|
    | 1 | 5 | 8 | 8 | 15 |
    | 2 | 10 | 11 | 10 | 16 |
    | 3 | 15 | 14 | 12 | 17 |
    | 9 | 45 | 32 | 24 | 23 |

    A wins up to 2 units. Then B wins up to 8, then C. Tariff D never wins at any amount. You can throw it away for good.

    Draw the tariffs as lines. The cheapest cost is the lower edge of the picture. This edge is called the **lower envelope**. It bends only one way, and along it the slopes get smaller: 5, 2, 1. That order is what makes fast answers possible.
    """,
    build="""
    **Building.** Sort the lines by falling slope. For equal slopes, only the lowest line can win. Add the lines one by one to a stack. Before you add line 3, look at the last two, lines 1 and 2:

    - Line 1 is best up to its meeting point with line 2, at x = (b₂ − b₁)/(m₁ − m₂).
    - Line 3 beats line 1 from x = (b₃ − b₁)/(m₁ − m₃).
    - If the second point is not to the right of the first, line 2 never wins alone. Remove it.

    Multiply out so that no division is needed: remove line 2 if (b₃ − b₁)·(m₁ − m₂) ≤ (b₂ − b₁)·(m₁ − m₃).

    For A, D and then B: (6 − 0)·(5 − 3) = 12 ≤ (5 − 0)·(5 − 2) = 15. D goes. For A, B and then C: 14·3 = 42 ≤ 6·4 = 24 is false. B stays.

    **Invariant:** the stack holds exactly the lines that win somewhere among those added so far, from left to right.

    **Asking.** For a fixed x, the values along the stack first fall, then rise. Binary search finds the turn. If the questions come with growing x, a pointer that only moves right is enough.

    **Where lines come from.** Take dp[i] = min (dp[j] + (S[i] − S[j])²). Expand the square. S[i]² depends only on i. The rest is −2·S[j] · S[i] + (dp[j] + S[j]²). For a fixed j this is a line with slope −2·S[j], evaluated at x = S[i].
    """,
    reason="""
    **Correct:** suppose line 2 is removed. Left of the meeting point of lines 1 and 3, line 1 is at most as high as line 2. Right of it, line 3 is. So line 2 is never needed. If it is kept, there is an interval between two meeting points where only line 2 is lowest.

    **The turn:** neighbours on the stack meet at growing x. For a given x, every pair that meets left of x prefers the right line, every pair that meets right of x prefers the left line. So the comparison "left is not worse" changes from false to true once.

    **Cost:** O(n log n) for sorting, O(n) for the stack, since each line leaves at most once. O(log n) per question.

    **Edge case:** parallel lines have no meeting point. The formula then compares fees only by accident. Treat equal slopes before the test.

    **When it does not apply:** the cost must split into (something from j)·(something from i) plus separate parts. A term such as √(S[i] − S[j]) does not. For such terms other properties help, for example a monotone best j.

    **Alternative:** a Li Chao tree. It is a segment tree over x that keeps one line per block. Lines may come in any order, mixed with questions, at O(log X) each. There is no intersection formula and no overflow in products of differences.

    **Languages:** with slopes up to 10⁹ and fees up to 10¹⁸ the cross products need 128 bits. C++ has `__int128`, Rust has `i128`. Comparing rounded floating-point meeting points gives wrong removals. Python needs no care here.
    """,
    code=C5,
    lines={
        at(C5, "sorted(lines"): "Falling slope. For equal slopes the lower line comes first.",
        at(C5, "hull[-1][0] == m3"): "A parallel line that comes later is not lower, so it never wins. Skip it.",
        at(C5, "(b3 - b1) * (m1 - m2) <="): "Both slope differences are positive, so multiplying out does not turn the comparison around.",
        at(C5, "if m1 * x + b1 <= m2 * x + b2"): "Compare two neighbours at x. If the left one is not worse, everything further right is not better either.",
        at(C5, "lo = mid + 1"): "The left one is worse, so the answer lies strictly to the right.",
    },
    predict=("A new tariff has 2 per unit and fee 7. Does the envelope change?",
             "No. It is parallel to B = (2, 6) and always 1 more expensive."),
    blanks=[(at(C5, "sorted(lines"), "-line[0]", "In which order do slopes appear on a lower envelope?"),
            (at(C5, "(b3 - b1) * (m1 - m2) <="), "(b2 - b1) * (m1 - m3)", "What is on the other side after multiplying out?"),
            (at(C5, "lo = mid + 1"), "mid + 1", "Where can the best line still be?")],
    mistake=(C5.replace("while len(hull) >= 2:", "if len(hull) >= 2:").replace("            else:\n                break\n", ""),
             "The first four tariffs still look right. After the flat rate (0, 7) is added, 1 unit costs 7 instead of 5. The flat rate makes both C and B useless, but this version removes only one of them. The search then runs over a list whose values no longer have a single turn.",
             "Repeat the test until the last line on the stack is really needed. Use `while`, not `if`."),
    checks=[
        ("Which recurrence fits lines?",
         ["dp[i] = min(dp[j] + a[j]·b[i] + c[i])", "dp[i] = min(dp[j] + max(a[j], b[i]))", "dp[i] = min(dp[j] + a[j]·b[i]·(i − j)²)"], 0,
         "For fixed j it is a line in b[i] with slope a[j] and fee dp[j]. c[i] can be added afterwards."),
        ("You need the *maximum* instead of the minimum. What changes?",
         ["Nothing", "Negate slopes and fees, take the minimum, negate the result", "The method does not work for maxima"], 1,
         "Mirroring the picture turns an upper envelope into a lower one."),
        ("All questions come with growing x. How can the search be simplified?",
         ["A pointer that only moves to the right", "Use the first line always", "No simplification is possible"], 0,
         "The best line moves right as x grows, so the pointer passes each line once."),
    ],
    exit="B10-E05", transfer="B10-E18", prereqs=["B09-L04", "B05-L06"],
    card=("When is the middle one of three lines with falling slopes useless for minimum queries?",
          "When lines 1 and 3 meet at or before the meeting point of lines 1 and 2: (b₃ − b₁)(m₁ − m₂) ≤ (b₂ − b₁)(m₁ − m₃)."),
    glossary={"lower envelope": "for every x, the smallest value among all lines",
              "slope": "how much a line rises when x grows by 1"},
)

C6 = """
def run(actions):
    inbox, outbox = [], []
    total = 0
    for action in actions:
        before = len(inbox)
        cost = 1
        if action == "in":
            inbox.append(total)
        else:
            if not outbox:
                while inbox:
                    outbox.append(inbox.pop())
                    cost += 1
            outbox.pop()
        total += cost
        charge = cost + len(inbox) - before
        print(f"{action:3}  cost {cost}  stored credit {len(inbox)}  charged {charge}")
    print("total cost", total, "for", len(actions), "actions")

run(["in", "in", "in", "in", "out", "out", "in", "out", "out", "out"])
"""

lesson(
    id="B10-L06", title="An expensive step that is already paid for", skill="amortized-analysis", minutes=32,
    objective="Bound the total cost of a sequence with a potential function, and state which changes to a problem make such a bound invalid.",
    retrieve=("A list doubles its space when it is full. One append can copy n values. Why is appending still called cheap?",
              "After a copy of n values, n further appends are free of copying. The total for n appends is below 3n."),
    first="""
    You have only stacks but need a queue. Use two. New items go onto the stack *inbox*. When somebody wants the oldest item, take it from the stack *outbox*. If outbox is empty, first turn the whole inbox over into it.

    Put in a, b, c, d. Each costs 1. The first "out" has to move four items and then remove one: cost 5. The second "out" costs 1.

    Is 5 bad? Look at item a. In its whole life it is put in once, moved once and taken out once. That is 3 steps. The same is true for every item. So n items never cost more than 3n steps, whatever the order of actions.

    The expensive step was paid by the four cheap steps before it. Making this sentence exact is called **amortized analysis**.
    """,
    build="""
    Choose a **potential** Φ. It is a number computed from the present state. It is 0 at the start and never negative. Think of it as saved credit.

    **Charged cost** of a step = real cost + (Φ after − Φ before).

    Add this up over all steps. The Φ values cancel except the first and the last: sum of charged costs = sum of real costs + Φ(end) − Φ(start). Since Φ(end) ≥ 0 = Φ(start), **the real total is at most the charged total**.

    For the two stacks, let Φ = number of items in inbox.

    | Action | Real cost | Φ before → after | Charged |
    |---|---|---|---|
    | in | 1 | 0 → 1 | 2 |
    | in, in, in | 1 each | 1 → 4 | 2 each |
    | out, 4 items moved | 5 | 4 → 0 | 1 |
    | out | 1 | 0 → 0 | 1 |

    Every action is charged at most 2. So 10 actions cost at most 20.

    **How to find a potential:**

    1. Find the expensive step. Ask what it uses up.
    2. Let Φ count that thing, times a factor if needed.
    3. Check that cheap steps raise Φ only a little.
    4. Check that the expensive step lowers Φ by about its real cost.
    """,
    reason="""
    **A second example.** Values up to V are halved, all values of a range at once, and zeros are skipped. Let Φ be the sum of the bit lengths. Each real halving lowers Φ by 1. So n values allow at most n·(log₂ V + 1) halvings in total, however large the ranges are. If somebody may write a new value into a cell, Φ rises by at most log₂ V + 1, and that write pays for it.

    **The guarantee:** amortized bounds hold for every sequence, worst case included. They are not averages over random input. They say nothing about a single step, which may still take O(n).

    **When the argument breaks:**

    - **Undo.** If the expensive "out" can be undone, it can be repeated. The credit is spent once, but the cost comes again and again.
    - **Many versions.** Two futures starting from the same full inbox both have to turn it over.
    - **A reverse operation.** Halving is fine and halving with resets is fine. Halving and *doubling* of whole ranges is not, because one cheap range operation restores all the credit that n cells have lost.

    **Counterexample for a careless bound:** a list that doubles when full and halves when half full. At the border, one append and one removal in turn each copy everything. Shrink at one quarter instead, and Φ works again.

    **Alternative:** if single steps must be fast, spread the work. Move two items per action instead of all at once.

    **Languages:** `std::vector`, Rust's `Vec` and Python's `list` all promise amortized O(1) for appending. None of them promises it for a single call.
    """,
    code=C6,
    lines={
        at(C6, "before = len(inbox)"): "The potential before the action.",
        at(C6, "if not outbox:"): "Turn over only when nothing is left. Doing it earlier would put newer items in front of older ones.",
        at(C6, "cost += 1"): "The real price of moving one item. This is what we want to bound.",
        at(C6, "charge = cost + len(inbox)"): "Real cost plus the change of the potential. This number never exceeds 2.",
        at(C6, 'print("total cost"'): "The real total is at most the sum of the charges, because the credit is never negative.",
    },
    predict=("Six items are put in. Then comes one out. What are the real cost and the charge of this out?",
             "Real cost 7: six moves and one removal. The credit falls from 6 to 0, so the charge is 1."),
    blanks=[(at(C6, "if not outbox:"), "not outbox", "When is it right to turn the inbox over?"),
            (at(C6, "charge = cost + len(inbox)"), "len(inbox) - before", "How did the stored credit change?")],
    mistake=("""
def run(actions):
    inbox, outbox = [], []
    total = 0
    for action in actions:
        before = len(inbox)
        cost = 1
        if action == "in":
            inbox.append(total)
        else:
            while inbox:
                outbox.append(inbox.pop())
                cost += 1
            outbox.pop()
            while outbox:
                inbox.append(outbox.pop())
                cost += 1
        total += cost
        charge = cost + len(inbox) - before
        print(f"{action:3}  cost {cost}  stored credit {len(inbox)}  charged {charge}")
    print("total cost", total, "for", len(actions), "actions")

run(["in", "in", "in", "in", "out", "out", "in", "out", "out", "out"])
""", "The answers would be the same, but the total cost is 31 instead of 15. The items are poured back after each out, so the credit is never used up and every out is expensive.",
             "Leave the items in the outbox. The order there is already right for the next removals."),
    checks=[
        ("A data structure has amortized cost O(1) per action. What does it promise for the 500th action?",
         ["It takes O(1)", "Nothing, but the first 500 actions together take O(500)", "It takes O(1) with high probability"], 1,
         "The promise is about sums from the start."),
        ("Which potential fits a counter in binary where +1 flips a run of ones to zeros?",
         ["The number of ones", "The value of the counter", "The number of zeros"], 0,
         "A long flip turns many ones into zeros and creates one new one. So the charged cost is at most 2."),
        ("The structure is copied, and the same expensive action is executed on 1000 copies. What happens to the bound?",
         ["It still holds", "It fails: every copy brings the full credit with it, but the credit was earned only once"], 1,
         "This is why amortized structures and saved versions do not mix without extra care."),
    ],
    exit="B10-E06", transfer="B10-E16", prereqs=["B03-L08", "B04-L08"],
    card=("Define the charged cost of a step with potential Φ. Why does it bound the real total?",
          "Real cost + Φ(after) − Φ(before). Summed up, the Φ values cancel except Φ(end) − Φ(start) ≥ 0, so the real total is not larger."),
    glossary={"potential": "a number computed from the state that measures saved-up work",
              "amortized cost": "a cost per step whose sum bounds the real cost of any sequence of steps"},
)

C7 = """
MOD = 10**9 + 7

def nth_term(rule, first, n):
    k = len(rule)

    def times(p, q):
        out = [0] * (2 * k - 1)
        for i, a in enumerate(p):
            for j, b in enumerate(q):
                out[i + j] = (out[i + j] + a * b) % MOD
        for d in range(2 * k - 2, k - 1, -1):
            for i in range(k):
                out[d - 1 - i] = (out[d - 1 - i] + out[d] * rule[i]) % MOD
        return out[:k]

    result = [1] + [0] * (k - 1)
    power = [0, 1] + [0] * (k - 2)
    while n:
        if n & 1:
            result = times(result, power)
        power = times(power, power)
        n >>= 1
    return sum(c * a for c, a in zip(result, first)) % MOD

rule, first = [1, 0, 2], [1, 1, 1]
slow = first[:]
while len(slow) < 12:
    slow.append(slow[-1] + 2 * slow[-3])
print("step by step:", slow)
print("by powers:   ", [nth_term(rule, first, i) for i in range(12)])
print("term 10^18:  ", nth_term(rule, first, 10**18))
"""

lesson(
    id="B10-L07", title="Jump to the far end of a recurrence", skill="linear-recurrences", minutes=38,
    objective="Compute term n of a linear recurrence of order k in O(k² log n), and set up the recurrence or transition matrix from a counting problem.",
    retrieve=("How do you compute 3^n mod p for n = 10¹⁸?",
              "Repeated squaring: about 60 squarings and at most 60 extra multiplications."),
    first="""
    A row is laid with tiles of length 1 (one kind) and length 3 (two kinds). Let a(n) be the number of rows of length n. The last tile is either short or long, so a(n) = a(n − 1) + 2·a(n − 3).

    The first values are a(0) = a(1) = a(2) = 1, then 3, 5, 7, 13. For n = 10¹⁸ you cannot go step by step.

    Try to express a far term by the first three. a(3) = 1·a(2) + 0·a(1) + 2·a(0). Then a(4) = a(3) + 2·a(1) = a(2) + 2·a(1) + 2·a(0). Every term is some mixture of a(0), a(1), a(2). The mixture for a(4) is (2, 2, 1).

    So the question is not "what is a(10¹⁸)?" but "which mixture belongs to 10¹⁸?". And mixtures can be combined: the one for 2n follows from the one for n.
    """,
    build="""
    Write x^n in place of a(n). The rule a(n) = a(n − 1) + 2·a(n − 3) becomes **x³ = x² + 2**. Use it to replace every power from x³ upwards. What remains has degree at most 2:

    | Power | Remainder | Mixture (a0, a1, a2) | Value with a = 1, 1, 1 |
    |---|---|---|---|
    | x³ | x² + 2 | (2, 0, 1) | 3 |
    | x⁴ | x³ + 2x = x² + 2x + 2 | (2, 2, 1) | 5 |
    | x⁵ | x³ + 2x² + 2x = 3x² + 2x + 2 | (2, 2, 3) | 7 |

    **Invariant:** if x^n leaves the remainder c₀ + c₁x + c₂x², then a(n) = c₀·a(0) + c₁·a(1) + c₂·a(2).

    1. Start with result = 1 and power = x.
    2. For each binary digit of n: if it is 1, multiply result by power. Then square power.
    3. After every multiplication, replace the highest power first, then the next lower one, down to degree k.
    4. Mix the first k terms with the coefficients of the result.

    **The matrix view.** Put the last k terms into a vector. One step is a fixed k × k matrix M. After n steps you have Mⁿ. This costs O(k³ log n), but it works for *any* fixed set of states with fixed transitions: an automaton that reads letters, a graph with a few nodes, a sum that is carried along as an extra state.
    """,
    reason="""
    **Correct:** let L send every polynomial to a number by L(xⁱ) = a(i), and extend it to sums. The recurrence says L(xᵐ·(x³ − x² − 2)) = 0 for every m ≥ 0. So L is zero on all multiples of the rule polynomial, and a polynomial and its remainder have the same value.

    **Why from the top down:** replacing x⁴ creates new x³ terms. If you treat x³ first, these new terms remain.

    **Cost:** each multiplication takes O(k²), and there are at most 2·log₂ n of them. With an NTT it is O(k log k log n). The matrix needs O(k³ log n).

    **Counterexample for the shortcut "find the period":** modulo p = 10⁹ + 7 the terms are periodic, but the period can be close to p^k. You will not see it.

    **What must stay fixed:** the coefficients may not depend on n. The rule a(n) = n·a(n − 1) does not fit. A term such as + n² does fit: carry n², n and 1 as extra states, because (n + 1)² = n² + 2n + 1.

    **Unknown rule:** if you can compute the first 2k terms and know that *some* rule of order at most k exists, the Berlekamp–Massey algorithm finds it. A rule that is only guessed from data is not proved.

    **Languages:** the product of two residues below 10⁹ + 7 fits into 64 bits, and so does a sum of up to 18 of them in unsigned form. Reduce in time. For n = 10¹⁸ use a 64-bit type.
    """,
    code=C7,
    lines={
        at(C7, "out = [0] * (2 * k - 1)"): "Two remainders of degree k − 1 multiply to degree 2k − 2.",
        at(C7, "for d in range(2 * k - 2"): "Remove the highest power first. Its replacement creates lower powers, which are treated later.",
        at(C7, "out[d - 1 - i] = "): "x^d is replaced by rule[0]·x^(d−1) + rule[1]·x^(d−2) + … .",
        at(C7, "power = [0, 1]"): "The polynomial x. For k = 1 it would have to be reduced at once, so this version needs k ≥ 2.",
        at(C7, "return sum(c * a"): "The remainder is the mixture. Now insert the first terms.",
    },
    predict=("What is the remainder of x⁶, and which value of a(6) follows from it?",
             "x·(3x² + 2x + 2) = 3x³ + 2x² + 2x = 5x² + 2x + 6. The coefficients add up to 13, so a(6) = 13."),
    blanks=[(at(C7, "for d in range(2 * k - 2"), "2 * k - 2, k - 1, -1", "Which powers must go, and in which order?"),
            (at(C7, "out[d - 1 - i] = "), "out[d] * rule[i]", "What does the replaced power contribute?"),
            (at(C7, "power = times"), "times(power, power)", "How do you double the exponent?")],
    mistake=(C7.replace("range(2 * k - 2, k - 1, -1)", "range(k, 2 * k - 1)"),
             "The terms are right up to a(3). From a(4) on they are wrong. The square of x² contains x⁴. Its replacement creates a new x³ that nobody removes any more.",
             "Go from the highest power down to degree k."),
    checks=[
        ("a(n) = a(n − 1) + a(n − 2) + 5. How do you make it fit?",
         ["It cannot fit", "Carry the constant 1 as an additional state", "Add 5·n at the end"], 1,
         "The state (a(n), a(n − 1), 1) has a fixed 3 × 3 transition."),
        ("The order is k = 200 and n = 10¹⁸. Why is the polynomial method preferred?",
         ["It is exact and the matrix is not", "k² log n is about 5·10⁶ steps, k³ log n about 10⁹", "The matrix does not fit into memory"], 1,
         "Both are exact modulo a prime. The difference is a factor of k."),
        ("Which problem does *not* lead to a fixed linear recurrence?",
         ["Rows of length n without two red tiles in a row", "Permutations of n items", "Walks with n steps in a graph with 5 nodes"], 1,
         "n! = n·(n − 1)! has a coefficient that grows with n."),
    ],
    exit="B10-E07", transfer="B10-E17", prereqs=["B06-L05", "B05-L03"],
    card=("How do you get term n of a linear recurrence of order k without a matrix?",
          "Compute x^n modulo the rule polynomial by repeated squaring. Its k coefficients tell you how to mix the first k terms."),
    glossary={"linear recurrence": "a rule that gives each term as a fixed mixture of the k terms before it",
              "order": "how many earlier terms the rule uses"},
)

C8 = """
from collections import Counter

def report(parent, colour):
    n = len(parent)
    bags = [Counter([c]) for c in colour]
    moved = 0
    different = [0] * n
    for v in range(n - 1, -1, -1):
        different[v] = len(bags[v])
        if v > 0:
            up = parent[v]
            small, large = bags[v], bags[up]
            if len(small) > len(large):
                small, large = large, small
            for c, k in small.items():
                large[c] += k
                moved += 1
            bags[up] = large
            bags[v] = None
    return different, moved

# Node 0 is the root. Every parent has a smaller number than its child.
parent = [-1, 0, 1, 2, 3, 1, 0]
colour = ["red", "blue", "red", "green", "blue", "grey", "red"]
different, moved = report(parent, colour)
for v, d in enumerate(different):
    print(f"node {v}: {d} colours")
print("entries moved:", moved)
"""

lesson(
    id="B10-L08", title="Reports that can be merged", skill="mergeable-summaries", minutes=35,
    objective="Decide whether a summary of two parts can be combined into the summary of the whole, and merge large collections by always moving the smaller one.",
    retrieve=("In a segment tree for the largest prefix sum, why is the largest prefix sum alone not enough per block?",
              "To combine two blocks you also need the total of the left block. The pair (total, best prefix) is enough."),
    first="""
    Two teams report how many different languages they speak. Team A says 3. Team B says 4. How many do they speak together? Between 4 and 7. The numbers do not tell you.

    If both teams send their *lists*, you can merge the lists and count. A list of languages is a **mergeable summary**: from the reports of two parts you can compute the report of the whole. A bare count is not.

    Now the price. In a company tree with 200,000 people every team passes its list upwards. In a long chain the list has 1, 2, 3, … entries. Copying it at every step costs about 2·10¹⁰.

    The remedy is one small decision. When two lists meet, do not make a third. Pour the *smaller* one into the larger one.
    """,
    build="""
    **Test for a summary.** Write down what a part reports. Then ask: can I compute the report of A and B together from the two reports alone? If not, add the missing fact and ask again.

    | Question | Report that merges |
    |---|---|
    | sum, minimum, count | the number itself |
    | average | sum and count |
    | second smallest | the two smallest values |
    | number of different colours | the set of colours |
    | longest block of equal letters | length, first run, last run, best |

    Some reports have constant size. Then merging is cheap and a segment tree or a tree walk does the rest. Others grow. For these, use **small to large**:

    1. Every node starts with a bag that contains only its own item.
    2. Handle children before parents.
    3. When child and parent meet, compare the *sizes* of their bags.
    4. Move the entries of the smaller bag into the larger one. The larger bag becomes the parent's bag.

    **Invariant:** when node v is reported, its bag holds exactly the items of its subtree.

    For the seven nodes in the code: the chain 4 → 3 → 2 → 1 carries a bag upwards that grows to {blue, green, red}. On the way to node 2 only one entry moves per step, the parent's own. At node 1 two entries move, blue and grey, because that bag is the smaller one there.
    """,
    reason="""
    **Correct:** the bag of v receives each child's bag once, complete, after the child is finished. Swapping the two names changes nothing in the union.

    **Cost if all colours differ:** whenever an entry is moved, its new bag has at least twice as many entries as its old one. A bag never holds more than n. So each entry moves at most log₂ n times.

    **Cost with equal colours:** two equal entries become one, so a bag may grow by less than that. But an entry that vanished never comes back, and at most n can vanish. With the potential Φ = Σ size · log₂(n / size) over all bags, these cases add only O(n). With hashing the total is O(n log n) expected.

    **Swapping is essential.** A chain with "always pour the child into the parent" moves 1 + 2 + 3 + … entries.

    **The old bags are gone.** The method destroys the children's bags. Read a node's answer *before* its bag is poured, or keep a persistent version.

    **Alternatives:** list the tree in the order of a walk. A subtree becomes a range, and range methods apply. Or merge segment trees: walk down both trees at once, and stop where one of them is empty. That also costs O(n log n) in total and can answer order questions such as "the k-th smallest".

    **What does not merge:** the median. From two medians you cannot get the median of the union. Keep the values, or a summary with a guaranteed error.

    **Languages:** in C++ use `swap` on the maps, which is O(1). In Rust, `std::mem::take` moves a bag out of the vector without a copy. In Python the names are swapped, never the contents.
    """,
    code=C8,
    lines={
        at(C8, "for v in range(n - 1"): "Parents have smaller numbers here, so counting down handles children first. For general trees compute such an order.",
        at(C8, "different[v] = len(bags[v])"): "Read the answer before the bag is poured into the parent's bag or replaced.",
        at(C8, "if len(small) > len(large)"): "This comparison gives the bound n log n. Without it a chain costs n²/2.",
        at(C8, "large[c] += k"): "Join the counts. Overwriting them would forget how often the colour was already present.",
        at(C8, "bags[up] = large"): "After a swap the larger bag was the child's. The parent must own it now.",
    },
    predict=("A chain of 1000 nodes, every node with its own colour. How many entries are moved?",
             "999. The parent's bag always has one entry, so exactly one entry moves at every step."),
    blanks=[(at(C8, "if len(small) > len(large)"), "len(small) > len(large)", "When must the roles change?"),
            (at(C8, "large[c] += k"), "+= k", "What if the colour is already there?"),
            (at(C8, "bags[up] = large"), "large", "Which bag does the parent keep?")],
    mistake=("""
def report(parent, colour):
    n = len(parent)
    different = [1] * n
    for v in range(n - 1, 0, -1):
        different[parent[v]] += different[v]
    return different

parent = [-1, 0, 1, 2, 3, 1, 0]
colour = ["red", "blue", "red", "green", "blue", "grey", "red"]
for v, d in enumerate(report(parent, colour)):
    print(f"node {v}: {d} colours")
""", "It reports the sizes of the subtrees: 7 colours at the root, although only 4 exist. Colours that occur in two parts are counted twice.",
             "A number of different colours cannot be merged. Pass on the set, and count at the end."),
    checks=[
        ("Which report is enough to get the *range* (largest minus smallest) of a union?",
         ["The range of each part", "The largest and the smallest value of each part", "The size of each part"], 1,
         "Ranges 5 and 5 may come from the same place or from places far apart."),
        ("What do you compare to decide which bag is poured?",
         ["The number of nodes in the subtrees", "The number of entries in the bags", "The depth of the nodes"], 1,
         "The work is the number of entries you move. Subtree sizes can be large while the bags are small."),
        ("All colours are different. How often can one entry be moved in total?", ["Once", "At most about log₂ n times", "Up to n times"], 1,
         "Each move at least doubles the number of items that share its bag."),
    ],
    exit="B10-E08", transfer="B10-E20", prereqs=["B07-L02", "B07-L04", "B10-L06"],
    card=("What makes a summary mergeable, and how do you merge growing summaries cheaply?",
          "The report of the union can be computed from the two reports alone. Pour the smaller bag into the larger one: each entry moves O(log n) times."),
    glossary={"mergeable summary": "a report about a part from which the report of a union can be computed",
              "small to large": "always moving the entries of the smaller collection into the larger one"},
)

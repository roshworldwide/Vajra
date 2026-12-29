from authoring import lesson


def at(code, piece, nth=1):
    """Line number of the nth line of `code` that contains `piece`."""
    hits = [i for i, l in enumerate(code.strip("\n").split("\n"), 1) if piece in l]
    return hits[nth - 1]


C1 = """
parent = list(range(6))
size = [1] * 6
log = []

def find(v):
    while parent[v] != v:
        v = parent[v]
    return v

def join(a, b):
    a, b = find(a), find(b)
    if a == b:
        log.append(0)
        return
    if size[a] < size[b]:
        a, b = b, a
    parent[b] = a
    size[a] += size[b]
    log.append(b)

def undo():
    b = log.pop()
    if b:
        size[parent[b]] -= size[b]
        parent[b] = b

def show(text):
    print(text, "roots", [find(v) for v in range(1, 6)], "log", log)

for a, b in [(1, 2), (3, 4), (2, 3), (1, 4)]:
    join(a, b)
    show(f"join {a} {b}:")
undo()
show("undo:    ")
undo()
show("undo:    ")
"""

lesson(
    id="B10-L01", title="Merge groups, then take it back", skill="rollback-dsu", minutes=30,
    objective="Build a union-find structure whose merges can be undone in reverse order, and explain why path compression has to go.",
    retrieve=("Union by size, without path compression. How deep can a tree with n nodes get?",
              "At most log₂ n. A node moves one level down only when its group joins a group that is at least as large, so its group at least doubles."),
    first="""
    Five devices. Join 1–2, then 3–4, then 2–3. Now {1, 2, 3, 4} is one group and 5 is alone. Somebody says: take the last cable back.

    What did the last join change? Group {3, 4} had root 3, and group {1, 2} had root 1. The join wrote `parent[3] = 1` and changed `size[1]` from 2 to 4. That is all. Two numbers.

    So you do not need a copy of the whole structure. You need a note that says "root 3 was hung somewhere". To go back, make 3 its own parent again and subtract its size from the root above it.

    A list of such notes is a **log**. Undoing means reading the log from the end. This is called **rollback**. It has one hard limit: you can take back only the *latest* change. To remove the first cable and keep the others, you need another idea, and the next lesson has it.
    """,
    build="""
    **State:** `parent`, `size`, and `log`. Each join adds exactly one entry: the root that was hung below another one, or 0 if the join changed nothing.

    | Step | What happens | log afterwards |
    |---|---|---|
    | join 1 2 | 2 goes below 1, size[1] = 2 | 2 |
    | join 3 4 | 4 goes below 3, size[3] = 2 | 2, 4 |
    | join 2 3 | roots 1 and 3, 3 goes below 1, size[1] = 4 | 2, 4, 3 |
    | join 1 4 | same root, nothing changes | 2, 4, 3, 0 |
    | undo | entry 0, nothing to repair | 2, 4, 3 |
    | undo | entry 3: size[1] = 4 − 2, parent[3] = 3 | 2, 4 |

    **Invariant:** the arrays depend only on the log. Whenever the log returns to an earlier length, both arrays hold exactly the values they had at that moment.

    1. `find(v)`: follow parents to the root. Write nothing.
    2. `join(a, b)`: find both roots. If they are equal, log 0. Otherwise hang the smaller root below the larger one, add the sizes and log the smaller root.
    3. `undo()`: take the last entry b. If b is not 0, subtract `size[b]` from its parent's size, then make b a root again.

    **More data can ride along.** Anything you store per root can be restored the same way. If the old value cannot be computed from the new one, as with a maximum, write the old value into the log.
    """,
    reason="""
    **Correct:** undo is the exact inverse of the last join. When b is taken off, its own size has not changed since it was hung, because later joins only touched roots, and those joins are already undone. So the subtraction gives the old value.

    **Cost:** O(log n) per find and join, O(1) per undo. Every join is undone at most once.

    **Why no path compression:** a find with compression rewrites many parents and logs none of them. Join 1–2, 3–4, 1–5, 1–3. A compressing find moves 4 directly below 1. Undo the last join: 3 is a root again, but 4 still points to 1. Node 4 is now in the wrong group.

    You could log every rewritten pointer. The structure would be correct again, but the famous nearly constant cost would be lost. That cost is an average over a sequence of operations in which expensive finds happen rarely. Undo can bring the expensive shape back again and again.

    **Alternative:** a persistent array keeps all versions and lets you return to any of them. It costs O(log n) time and memory per write. If undo runs strictly backwards, the log is smaller and faster.

    **Languages:** in C++ the log can store a pointer to the changed variable together with its old value. In Rust the borrow checker does not allow that. Store the index instead, as in the code here.
    """,
    code=C1,
    lines={
        at(C1, "while parent[v] != v"): "The walk only reads. Any write here would need its own log entry.",
        at(C1, "log.append(0)"): "A join inside one group changes nothing, but it still gets an entry. Then one undo always belongs to one join.",
        at(C1, "if size[a] < size[b]"): "Without this line the trees can become chains, and find costs O(n). There is no compression to repair that.",
        at(C1, "log.append(b)"): "b is the root that lost its independence. Its parent and its size are enough to go back.",
        at(C1, "size[parent[b]] -= size[b]"): "First repair the size above, while `parent[b]` still tells you where b was hung. Swap this with the next line and the size of b itself becomes 0.",
    },
    predict=("After the four joins, undo is called twice. Is device 4 still connected to device 1?",
             "No. The first undo belongs to the join 1 4, which changed nothing. The second one takes back 2 3, and {3, 4} is on its own again."),
    blanks=[(at(C1, "log.append(0)"), "log.append(0)", "What must happen even when nothing changes?"),
            (at(C1, "log.append(b)"), "b", "Which root has to be freed later?"),
            (at(C1, "size[parent[b]] -= size[b]"), "size[b]", "By how much did the upper group grow?")],
    mistake=("""
parent = list(range(6))
size = [1] * 6
log = []

def find(v):
    while parent[v] != v:
        v = parent[v]
    return v

def join(a, b):
    a, b = find(a), find(b)
    if a == b:
        return
    if size[a] < size[b]:
        a, b = b, a
    parent[b] = a
    size[a] += size[b]
    log.append(b)

def undo():
    b = log.pop()
    size[parent[b]] -= size[b]
    parent[b] = b

def show(text):
    print(text, "roots", [find(v) for v in range(1, 6)], "log", log)

for a, b in [(1, 2), (3, 4), (2, 3), (1, 4)]:
    join(a, b)
    show(f"join {a} {b}:")
undo()
show("undo:    ")
undo()
show("undo:    ")
""", "The first undo already separates 3 and 4 from the rest, although only the useless cable 1 4 was taken back. The second undo then breaks 3 and 4 apart.",
             "Log every join, also one that finds equal roots. The entry 0 keeps joins and undos in step."),
    checks=[
        ("You also store the largest group size in one variable. How do you undo it?",
         ["Subtract the size of the removed group", "Write the old maximum into the log and restore it", "Search all roots after each undo"], 1,
         "A maximum has no inverse. After 4 and 4 the maximum may have been 4 or less before. The third way works but costs O(n) per undo."),
        ("Why does undo not call find?",
         ["Because find would be too slow", "Because b was hung directly below a root, so parent[b] is that root", "Because the sizes are not needed"], 1,
         "All later joins are undone already, so the node above b is a root at this moment."),
        ("Path compression with fully logged writes: what is lost?",
         ["Correctness", "The nearly constant average cost", "Nothing"], 1,
         "The result is right, but an expensive find can be paid for many times after repeated undos."),
    ],
    exit="B10-E01", transfer="B10-E21", prereqs=["B06-L02"],
    card=("What does one log entry of a rollback union-find contain, and when is an entry written?",
          "The root that was hung below another root, or 0. An entry is written for every join, also when nothing changes."),
    glossary={"rollback": "returning to an earlier state by undoing the latest changes in reverse order",
              "path compression": "letting find write shorter paths into the structure while it searches"},
)

C2 = """
def groups_over_time(n, ops):
    size = 1
    while size < len(ops):
        size *= 2
    alive, born = [[] for _ in range(2 * size)], {}
    def cover(lo, hi, cable):
        lo, hi = lo + size, hi + size
        while lo < hi:
            if lo & 1:
                alive[lo].append(cable)
                lo += 1
            if hi & 1:
                hi -= 1
                alive[hi].append(cable)
            lo, hi = lo // 2, hi // 2
    for t, op in enumerate(ops):
        if op[0] == "+":
            born[op[1]] = (t, op[2:])
        elif op[0] == "-":
            start, cable = born.pop(op[1])
            cover(start, t, cable)
    for start, cable in born.values():
        cover(start, len(ops), cable)
    parent, weight, log = list(range(n + 1)), [1] * (n + 1), []
    def visit(v):
        before = len(log)
        for a, b in alive[v]:
            while parent[a] != a: a = parent[a]
            while parent[b] != b: b = parent[b]
            if a != b:
                if weight[a] < weight[b]: a, b = b, a
                parent[b] = a
                weight[a] += weight[b]
                log.append(b)
        if v < size:
            visit(2 * v)
            visit(2 * v + 1)
        elif v - size < len(ops) and ops[v - size][0] == "?":
            print(f"time {v - size}: {n - len(log)} groups")
        while len(log) > before:
            b = log.pop()
            weight[parent[b]] -= weight[b]
            parent[b] = b
    visit(1)
groups_over_time(4, [("+", "a", 1, 2), ("+", "b", 2, 3), "?", ("-", "a"), "?", ("+", "c", 1, 3), "?"])
"""

lesson(
    id="B10-L02", title="Give every edge a lifetime", skill="offline-dynamic-connectivity", minutes=40,
    objective="Turn a history with additions and removals into one that only adds and undoes, by placing each edge's lifetime on a segment tree over time.",
    retrieve=("In a segment tree over 8 positions, how many blocks does the half-open range [1, 7) need?",
              "Four: [1, 2), [2, 4), [4, 6) and [6, 7). A range never needs more than about 2·log₂ of the length."),
    first="""
    Four devices. The day's list says: add cable a = 1–2, add b = 2–3, question, remove a, question, add c = 1–3, question. Each question asks for the number of groups.

    With additions only, union-find would do. The removal of a is the problem: a is not the latest change, so rollback cannot reach it without also losing b.

    But you hold the whole list before you start. That is what **offline** means. Number the lines 0 to 6. Cable a is active during [0, 3), cable b during [1, 7), cable c during [5, 7). Nothing is "removed" any more. Each cable has a **lifetime**, from the line that adds it up to the line that removes it, or to the end of the list.

    Now the question at line 4 reads: which lifetimes contain 4? Only b. So the answer is 3 groups. The remaining task is to collect these cables without starting again for every question.
    """,
    build="""
    Build a segment tree over the line numbers. Cut each lifetime into its few canonical blocks and store the cable there.

    | Cable | Lifetime | Blocks with 8 leaves |
    |---|---|---|
    | a | [0, 3) | [0, 2), [2, 3) |
    | b | [1, 7) | [1, 2), [2, 4), [4, 6), [6, 7) |
    | c | [5, 7) | [5, 6), [6, 7) |

    **Interval invariant:** the blocks of one cable do not overlap, and together they are exactly its lifetime. So on the path from the root to leaf t, a cable appears **exactly once** if it is active at time t, and not at all otherwise.

    1. Read all lines. Compute each lifetime and store the cable in its blocks. Cables that are never removed live until the end.
    2. Walk the tree from the root. On entering a block, note the length of the log and join all cables stored there.
    3. At a leaf that is a question, print the answer from the present state.
    4. On leaving a block, undo until the log has its old length.

    The walk enters and leaves blocks like brackets. The latest change is always undone first. That is exactly what rollback can do.

    To follow it once by hand, go to leaf 4: root (nothing), [4, 8) (nothing), [4, 6) (b), [4, 5) (nothing). One successful join, so 4 − 1 = 3 groups.
    """,
    reason="""
    **Correct:** at leaf t the structure contains the joins of all blocks on the path and no others, because every block that was left has been undone. By the interval invariant these are exactly the active cables.

    **Cost:** with q lines, a lifetime has O(log q) blocks. Every stored copy is joined once and undone once, at O(log n) each. Total O(n + q log q log n) time and O(n + q log q) memory. The slow way, a fresh search for every question, costs O(q · (n + q)).

    **A tempting shortcut:** "count a group more when the removed cable was one that had joined two groups". Take the triangle 1–2, 2–3, 1–3 and remove 1–2. The cable 1–3 was useless when it came, but now it holds the group together. The shortcut says 2 groups. The truth is 1.

    **What the state may be:** anything a join can change and undo can restore. The number of groups, the largest group, whether two marked nodes meet, or a property that some cables break. For the last kind a yes/no flag is not enough, because two different cables may break it, and one of them may leave first. Count the causes.

    **The assumption:** all removals are known in advance. Without that you cannot place a cable, because the end of its lifetime is missing.

    **Alternative:** link-cut trees, ordered by removal time, or fully online structures. They are longer to write and harder to get right.

    **Languages:** the recursion here is only log₂ q deep, so it is safe in all three languages. In C++ and Rust, one shared array of (block, cable) pairs is much faster than a separate vector per block.
    """,
    code=C2,
    lines={
        at(C2, "if lo & 1:"): "An odd block on the left edge is a right child. Its parent would cover a time before the lifetime, so store the cable here.",
        at(C2, "cover(start, t, cable)"): "The lifetime ends before line t. At the removal itself the cable is already gone.",
        at(C2, "for start, cable in born.values()"): "Cables that were never removed. Leave this loop out and they vanish from the whole history.",
        at(C2, "before = len(log)"): "The state on entering. The end of this visit must return to exactly this length.",
        at(C2, "for a, b in alive[v]"): "Everything stored here is active during the whole block, so it is joined once for all leaves below.",
        at(C2, "groups\")"): "The log contains only successful joins. Each one reduces the number of groups by 1.",
        at(C2, "while len(log) > before"): "Undo before the walk goes to the neighbouring block. Otherwise cables from the past leak into later questions.",
    },
    predict=("Cable c = 1–3 is added at line 5. How many groups does the question at line 6 report?",
             "2. Cables b and c are active: 1, 2 and 3 are together, 4 is alone."),
    blanks=[(at(C2, "cover(start, t, cable)"), "t", "Where does the lifetime end?"),
            (at(C2, "cover(start, len(ops), cable)"), "len(ops)", "How long does a cable live that nobody removes?"),
            (at(C2, "while len(log) > before"), "len(log) > before", "How far back do you go?")],
    mistake=(C2.replace("""    for start, cable in born.values():
        cover(start, len(ops), cable)
""", ""), "Every question reports too many groups: 3, 4 and 4. Cables b and c are never removed, so no removal line ever stored them.",
             "After reading all lines, go through the cables that are still open and give them the lifetime [start, number of lines)."),
    checks=[
        ("Why does a leaf see each active cable exactly once?",
         ["Because duplicates are removed at the end", "Because the canonical blocks of a lifetime do not overlap and cover it exactly", "Because each cable is stored only at leaves"], 1,
         "Two blocks on the same path would overlap, and canonical blocks never do."),
        ("Which change of the task destroys the method?",
         ["Two cables may join the same devices", "The questions must be answered before later lines are known", "A cable may join a device to itself"], 1,
         "Then the end of a lifetime is unknown when the cable has to be stored."),
        ("A structure should report whether *some* active cable is faulty. Two faulty cables are active, and one leaves. What must be stored?",
         ["A yes/no flag", "The number of faulty cables", "The latest faulty cable"], 1,
         "Leaving one faulty cable must not clear the alarm of the other."),
    ],
    exit="B10-E02", transfer="B10-E19", prereqs=["B10-L01", "B07-L04", "B07-L07"],
    card=("Edges come and go, and the whole history is known. How do you avoid deletions?",
          "Give each edge the lifetime [added, removed), store it in O(log q) blocks of a segment tree over time, and walk the tree with a rollback union-find."),
    glossary={"offline": "all operations are known before the first answer is due",
              "canonical blocks": "the few segment-tree nodes that together cover a range exactly"},
)

C3 = """
MOD = 998244353

def transform(a, w):
    if len(a) == 1:
        return a
    even = transform(a[0::2], w * w % MOD)
    odd = transform(a[1::2], w * w % MOD)
    half = len(a) // 2
    out, x = [0] * len(a), 1
    for k in range(half):
        t = x * odd[k] % MOD
        out[k] = (even[k] + t) % MOD
        out[k + half] = (even[k] - t) % MOD
        x = x * w % MOD
    return out

def multiply(a, b):
    need = len(a) + len(b) - 1
    size = 1
    while size < need:
        size *= 2
    w = pow(3, (MOD - 1) // size, MOD)
    fa = transform(a + [0] * (size - len(a)), w)
    fb = transform(b + [0] * (size - len(b)), w)
    fc = [x * y % MOD for x, y in zip(fa, fb)]
    c = transform(fc, pow(w, MOD - 2, MOD))
    shrink = pow(size, MOD - 2, MOD)
    return [x * shrink % MOD for x in c[:need]]

starters = [0, 1, 2]
mains = [0, 1, 0, 1]
for total, ways in enumerate(multiply(starters, mains)):
    print(f"total {total}: {ways} ways")
"""

lesson(
    id="B10-L03", title="Every pair at once", skill="convolution", minutes=40,
    objective="Count all pair sums in O(n log n) by turning two count lists into polynomials and multiplying them with a number-theoretic transform.",
    retrieve=("Two lists hold how many items of each price exist. How do you count pairs with total 4 directly?",
              "Add a[i] · b[4 − i] over all i. Doing this for every total costs O(n²)."),
    first="""
    A menu has three starters: one costs 1, two cost 2. It has two mains: one costs 1, one costs 3. How many different meals cost exactly 3?

    Write the counts as lists. Starters: `a = [0, 1, 2]`. Mains: `b = [0, 1, 0, 1]`. The position is the price. For a total of 3 the starter has price i and the main has price 3 − i. So add a[0]·b[3] + a[1]·b[2] + a[2]·b[1] = 0 + 0 + 2 = 2.

    Do this for every total: `[0, 0, 1, 2, 1, 2]`. This list is the **convolution** of a and b.

    You have met it before under another name. Multiply x + 2x² by x + x³. You get x² + 2x³ + x⁴ + 2x⁵. Same numbers. Multiplying polynomials *is* counting pair sums.
    """,
    build="""
    The direct sum needs O(n²) multiplications. The way around it uses a second description of a polynomial: its **values** at enough points. In this form a product is easy, because you multiply value by value.

    | Point x | A(x) = x + 2x² | B(x) = x + x³ | product |
    |---|---|---|---|
    | 1 | 3 | 2 | 6 |
    | 2 | 10 | 10 | 100 |
    | −1 | 1 | −2 | −2 |

    The result has degree 5, so six values determine it. In general you need at least `len(a) + len(b) − 1` points.

    **The fast change of form.** Split a polynomial into even and odd positions: A(x) = E(x²) + x·O(x²). If w is a root of unity of order N, the points 1, w, w², … come in pairs x and −x with the same square. So one half-size answer serves two points:

    - A(x) = E(x²) + x·O(x²)
    - A(−x) = E(x²) − x·O(x²)

    1. Choose N, a power of two, with N ≥ len(a) + len(b) − 1. Fill both lists with zeros up to N.
    2. Transform both lists.
    3. Multiply position by position.
    4. Transform back: use w⁻¹ instead of w, then divide by N.

    **Which numbers?** Complex roots of unity work and are called FFT. Modulo the prime 998244353 = 119·2²³ + 1 there are exact roots of unity for every N up to 2²³, made from the generator 3. This version is called NTT. It never rounds.
    """,
    reason="""
    **Correct:** two polynomials of degree below N that agree at N different points are equal. The transform evaluates at N different points, so the values determine the product. The inverse works because Σ wʲᵏ over all k is N for j = 0 and 0 for every other j below N.

    **Cost:** T(N) = 2·T(N/2) + O(N), so O(N log N).

    **Too few points:** with N smaller than the true length, wᴺ = 1 makes position N count as position 0. The end of the result is added to its beginning. This is a *cyclic* convolution. For a ring it is exactly what you want. For everything else it is a silent error.

    **Too large counts:** the result is known only modulo 998244353. A count of 10¹⁰ does not fit. Either prove that the counts stay smaller, or work with two primes and combine them, or use floating-point FFT and check the rounding error.

    **Signed positions:** for differences b − a, reverse one list. The sum (M − a) + b is a difference with an offset.

    **Alternatives:** if one list has only k nonzero entries, the direct sum costs O(k·n) and may win. Karatsuba's method needs O(n^1.58) and works with any numbers.

    **Languages:** Python can multiply huge integers directly, and packing the counts into one integer is a known trick. It uses Karatsuba inside, so it is fast in practice but not O(n log n). In C++ and Rust the product of two residues needs 64 bits before the remainder is taken. For long lists replace the recursion by a loop over block lengths.
    """,
    code=C3,
    lines={
        at(C3, "even = transform"): "The even positions form a polynomial in x². Its root of unity is w², which has half the order.",
        at(C3, "out[k + half]"): "The point w^(k + half) is −w^k. Same two halves, other sign. This line is where the time is saved.",
        at(C3, "need = len(a)"): "The highest position is (len(a) − 1) + (len(b) − 1), and position 0 counts too.",
        at(C3, "while size < need"): "Stop one power too early and the last totals are added to the first ones.",
        at(C3, "pow(3, (MOD - 1) // size, MOD)"): "3 has order MOD − 1. Raised to this power it has order exactly `size`.",
        at(C3, "fc = ["): "In the form of values, multiplication is position by position.",
        at(C3, "shrink = "): "Going forth and back multiplies everything by `size`. Divide it out with the modular inverse.",
    },
    predict=("Both lists have length 100. Which transform size is chosen?",
             "The result has 199 positions, so the size is 256."),
    blanks=[(at(C3, "need = len(a)"), "len(a) + len(b) - 1", "How many different totals are possible?"),
            (at(C3, "out[k + half]"), "even[k] - t", "What changes at the opposite point?"),
            (at(C3, "fc = ["), "x * y % MOD", "How do two value lists give the product?")],
    mistake=(C3.replace("need = len(a) + len(b) - 1", "need = max(len(a), len(b))"),
             "It prints four totals: 1, 2, 1, 2. The six real totals did not fit into size 4. Totals 4 and 5 were added to totals 0 and 1.",
             "The size must reach the length of the *result*, len(a) + len(b) − 1, not the length of the inputs."),
    checks=[
        ("Counts can reach 5·10⁹. You compute modulo 998244353. What do you get?",
         ["The right counts", "The counts modulo 998244353, which may differ from the counts", "An error message"], 1,
         "The transform is exact, but only for remainders."),
        ("You need the number of pairs with b − a = d for every d. What do you do?",
         ["Reverse the list a, then convolve", "Subtract the two transforms", "It cannot be done with a convolution"], 0,
         "Position M − a plus position b gives M + (b − a). Read the answer for d at position M + d."),
        ("Two rings with 8 teeth each are compared in all 8 rotations. Which transform size would give the ring answers directly?",
         ["8, because positions should wrap", "15", "16, wrapping is always an error"], 0,
         "Here wrapping around is the meaning of the task. With a length that is not a power of two, use a larger size and fold the result yourself."),
    ],
    exit="B10-E03", transfer="B10-E15", prereqs=["B06-L05"],
    card=("What is the smallest allowed transform size for multiplying lists of lengths n and m, and what happens below it?",
          "A power of two ≥ n + m − 1. Below it, high positions wrap around and are added to low ones."),
    glossary={"convolution": "the list whose position s holds the sum of a[i] · b[s − i] over all i",
              "root of unity": "a number w with wᴺ = 1 whose powers 1, w, …, wᴺ⁻¹ are all different"},
)

C4 = """
def suffix_order(s):
    n = len(s)
    rank = [ord(c) for c in s]
    order = sorted(range(n), key=lambda i: rank[i])
    k = 1
    while True:
        key = [(rank[i], rank[i + k] if i + k < n else -1) for i in range(n)]
        order.sort(key=lambda i: key[i])
        new = [0] * n
        for a, b in zip(order, order[1:]):
            new[b] = new[a] + (key[a] != key[b])
        rank = new
        if n == 0 or rank[order[-1]] == n - 1:
            return order, rank
        k *= 2

def common_prefixes(s, order, rank):
    n, h = len(s), 0
    lcp = [0] * n
    for i in range(n):
        if rank[i] == 0:
            h = 0
            continue
        j = order[rank[i] - 1]
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        lcp[rank[i]] = h
        h = max(h - 1, 0)
    return lcp

s = "abaab"
order, rank = suffix_order(s)
lcp = common_prefixes(s, order, rank)
new_pieces = 0
for i, shared in zip(order, lcp):
    new_pieces += len(s) - i - shared
    print(f"start {i}  shared {shared}  {s[i:]}")
print("different pieces:", new_pieces)
"""

lesson(
    id="B10-L04", title="All endings of a text in alphabetical order", skill="suffix-structures", minutes=40,
    objective="Sort all suffixes of a text in O(n log² n), compute the shared prefixes of neighbours in O(n), and read facts about all substrings from the two lists.",
    retrieve=("How many substrings does a text of length n have, counted with their positions?",
              "n(n + 1)/2. For n = 200,000 that is 2·10¹⁰, too many to list."),
    first="""
    Take the text `abaab`. Its suffixes, the endings of the text, are `abaab`, `baab`, `aab`, `ab` and `b`. Sort them like words in a dictionary:

    `aab`, `ab`, `abaab`, `b`, `baab`

    Every substring is the beginning of some suffix. And now all suffixes with the same beginning stand next to each other. The piece `ab` begins two neighbours, so it occurs twice. The piece `b` also begins two neighbours.

    You do not store the sorted texts. You store where each one starts: 2, 3, 0, 4, 1. This list is the **suffix array**. Next to it you store how many letters each suffix shares with the one before it: 0, 1, 2, 0, 1. This is the **LCP list**, for longest common prefix.

    Two lists of n numbers now describe all n(n + 1)/2 substrings.
    """,
    build="""
    **Sorting by doubling.** Comparing two suffixes letter by letter costs O(n). Instead, sort by the first letter, then by the first 2, 4, 8, … letters. A suffix of length 2k from i consists of the k letters from i and the k letters from i + k. Both already have a rank. So you compare two pairs of numbers.

    Ranks for `abaab`:

    | start | 0 | 1 | 2 | 3 | 4 |
    |---|---|---|---|---|---|
    | by 1 letter | a | b | a | a | b |
    | by 2 letters | 1 | 3 | 0 | 1 | 2 |
    | by 4 letters | 2 | 4 | 0 | 1 | 3 |

    With 2 letters, starts 0 and 3 are still tied (`ab` and `ab`). With 4 letters, `abaa` and `ab` differ, and all ranks are different.

    **Shared prefixes (Kasai's method).** Go through the starts in *text* order, not in sorted order.

    1. Let j be the suffix just before suffix i in sorted order. Count equal letters, h of them.
    2. Go to start i + 1. Remove the first letter from both: suffixes i + 1 and j + 1 share at least h − 1 letters, and the direct neighbour of i + 1 shares at least as many.
    3. So continue counting from h − 1 instead of 0.

    **Invariant:** before the letters are compared for start i, the first h letters are known to be equal.

    **Reading an answer.** The suffix at start i has n − i beginnings. The first `lcp` of them already appeared at the neighbour above. The others are new. Adding them up counts the *different* substrings: 3 + 1 + 3 + 1 + 3 = 11.
    """,
    reason="""
    **Order is correct:** after the step for k, ranks compare the first 2k letters. A missing second half gets −1, because a shorter text comes before its extensions. When all ranks differ, the order is final. This happens after at most log₂ n + 1 steps.

    **LCP is correct:** if suffixes i and j share h ≥ 1 letters and j comes before i, then j + 1 comes before i + 1, and they share h − 1. Every suffix between them shares at least that much too.

    **Cost:** O(n log² n) with comparison sorting, O(n log n) with counting sort. For the LCP list, h rises at most 2n times in total, because it falls by at most 1 per start. So O(n).

    **A useful fact:** the shared prefix of any two suffixes is the *minimum* of the LCP values between them. So "occurs at least 3 times with length L" becomes "two neighbouring LCP values are ≥ L".

    **Alternatives:** a suffix automaton does the same work in O(n), letter by letter, and is good when the text grows. Its counts live on states and not on positions, which is harder to picture. Hashing with binary search is shorter to write, but it can collide, and a fixed modulus can be attacked.

    **Several texts:** join them with separator characters that occur nowhere else, and never count a piece that crosses a separator.

    **Languages:** slicing `s[i:]` as a sort key costs O(n²) memory in Python for a text like `aaaa…`. In C++ use `string_view` for printing only. In Rust work on bytes, not on `char` positions.
    """,
    code=C4,
    lines={
        at(C4, "key = [(rank[i]"): "First half, second half. If the second half does not exist, −1 puts the shorter suffix first.",
        at(C4, "new[b] = new[a]"): "Equal keys keep equal ranks. If you number them 0, 1, 2, … regardless, ties are decided too early.",
        at(C4, "rank[order[-1]] == n - 1"): "All ranks are different, so more letters cannot change the order.",
        at(C4, "j = order[rank[i] - 1]"): "The neighbour directly above in sorted order. The first suffix has none.",
        at(C4, "h = max(h - 1, 0)"): "Keep what is already known. With h = 0 here the result is the same, but `aaaa…` costs O(n²).",
        at(C4, "new_pieces += "): "All beginnings of this suffix minus those that the neighbour above has already shown.",
    },
    predict=("For the text `aaaa`, what are the LCP values, and how many different substrings are there?",
             "Sorted: `a`, `aa`, `aaa`, `aaaa`. LCP: 0, 1, 2, 3. Each suffix adds one new piece, so 4."),
    blanks=[(at(C4, "key = [(rank[i]"), "rank[i + k]", "Which rank describes the second half?"),
            (at(C4, "j = order[rank[i] - 1]"), "rank[i] - 1", "Which neighbour do you compare with?"),
            (at(C4, "new_pieces += "), "len(s) - i - shared", "Which beginnings are new here?")],
    mistake=(C4.replace("new[b] = new[a] + (key[a] != key[b])", "new[b] = new[a] + 1"),
             "Starts 0 and 3 are tied after two letters. The tie is broken by accident, and `abaab` stays in front of `ab`. The list is no longer sorted, and the count of pieces is 10 instead of 11.",
             "Give equal keys the same rank. Ties must survive until more letters decide them."),
    checks=[
        ("How do you see that a piece of length 4 occurs at least three times?",
         ["One LCP value is ≥ 12", "Two neighbouring LCP values are ≥ 4", "Three neighbouring LCP values are ≥ 4"], 1,
         "Three suffixes in a row have two gaps between them."),
        ("Suffixes at sorted positions 2 and 6 are compared. What is their longest common prefix?",
         ["The sum of the LCP values 3 to 6", "The smallest of the LCP values 3 to 6", "The LCP value at 6"], 1,
         "A shared beginning must survive every step in between."),
        ("Why does Kasai's method go through the text from left to right?",
         ["Because then the known length falls by at most 1 per step", "Because the suffix array is sorted that way", "It could use any order"], 0,
         "The step from i to i + 1 removes one letter. In sorted order nothing would carry over."),
    ],
    exit="B10-E04", transfer="B10-E22", prereqs=["B07-L06", "B07-L08"],
    card=("What do the suffix array and the LCP list store, and how do you count different substrings with them?",
          "Starts of the suffixes in sorted order, and the shared prefix length of each with its predecessor. The count is Σ (length of suffix − lcp)."),
    glossary={"suffix": "the rest of a text from some position to the end",
              "LCP": "longest common prefix, the number of equal letters at the beginning of two texts"},
)

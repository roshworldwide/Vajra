from authoring import lesson


def at(code, piece, nth=1):
    """Line number of the nth line of `code` that contains `piece`."""
    hits = [i for i, l in enumerate(code.strip("\n").split("\n"), 1) if piece in l]
    return hits[nth - 1]


C1 = """
from heapq import heappush, heappop

def cheapest_flow(n, roads, s, t):
    out = [[] for _ in range(n)]
    to, room, price = [], [], []
    for a, b, r, p in roads:
        for v, w, free, cost in ((a, b, r, p), (b, a, 0, -p)):
            out[v].append(len(to))
            to.append(w); room.append(free); price.append(cost)
    height = [0] * n
    flow = total = 0
    while True:
        dist, via = [10**18] * n, [-1] * n
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, v = heappop(heap)
            if d > dist[v]:
                continue
            for e in out[v]:
                w = to[e]
                new = d + price[e] + height[v] - height[w]
                if room[e] > 0 and new < dist[w]:
                    dist[w], via[w] = new, e
                    heappush(heap, (new, w))
        if dist[t] == 10**18:
            return flow, total
        for v in range(n):
            if dist[v] < 10**18:
                height[v] += dist[v]
        v, path = t, []
        while v != s:
            path.append(via[v])
            v = to[via[v] ^ 1]
        push = min(room[e] for e in path)
        for e in path:
            room[e] -= push
            room[e ^ 1] += push
        flow, total = flow + push, total + push * height[t]
        print("path", [s] + [to[e] for e in reversed(path)], "costs", height[t])

# 0 = start, 1 = Ada, 2 = Ben, 3 = letter, 4 = contract, 5 = end
roads = [(0, 1, 1, 0), (0, 2, 1, 0), (1, 3, 1, 1), (1, 4, 1, 2), (2, 3, 1, 3), (2, 4, 1, 9), (3, 5, 1, 0), (4, 5, 1, 0)]
print("flow and cost:", cheapest_flow(6, roads, 0, 5))
"""

lesson(
    id="B11-L01", title="Send units where they cost least", skill="min-cost-flow", minutes=45,
    objective="Model an assignment with costs as a flow network and find the cheapest flow of every size by repeated shortest paths with corrected costs.",
    retrieve=("In a maximum-flow algorithm, what is the backward edge for?",
              "It allows a later path to take back flow. Sending one unit along it cancels one unit on the forward edge."),
    first="""
    Two translators, two jobs. Ada asks 1 for the letter and 2 for the contract. Ben asks 3 for the letter and 9 for the contract. Each takes one job.

    The cheapest single pair is Ada with the letter, for 1. If you fix that, Ben must take the contract, and the total is 10. The best plan costs 5: Ada takes the contract for 2, Ben the letter for 3.

    How can you get from the first plan to the second without starting again? Ben takes the letter (+3). Ada gives it up (−1). Ada takes the contract (+2). The extra cost is 4, and 1 + 4 = 5.

    This chain is a path that runs *backwards* over a decision already made, and going backwards refunds its price. A flow network does this bookkeeping for you.
    """,
    build="""
    **Model:** one unit of flow is one decision. Edges have a capacity (how many units) and a price per unit. For the translators: start → translator (capacity 1, price 0), translator → job (1, the fee), job → end (1, 0).

    **Residual network:** a used edge a → b with price p gets a backward edge b → a with price −p.

    | Round | Cheapest path in the residual network | Extra cost | Flow | Total |
    |---|---|---|---|---|
    | 1 | start, Ada, letter, end | 1 | 1 | 1 |
    | 2 | start, Ben, letter, *back to* Ada, contract, end | 3 − 1 + 2 = 4 | 2 | 5 |

    **Invariant:** after each round, the flow is the cheapest among all flows of its size.

    **Negative prices** break Dijkstra's algorithm. The remedy is a number `height[v]` per node, the distance from the start in the previous round. Use the corrected price: p + height[a] − height[b]. It is never negative on a residual edge. Along a whole path the heights cancel, except at the two ends, so the cheapest path stays the cheapest.

    1. Find the shortest distances with corrected prices. If the end is unreachable, stop.
    2. Add the distances to the heights. `height[end]` is now the true price of the path.
    3. Push as much as the path allows. Reduce forward room, increase backward room.
    4. Repeat until the wanted amount is sent.
    """,
    reason="""
    **Why cheapest paths suffice:** a flow is cheapest for its size exactly when its residual network has no cycle of negative total price. Such a cycle could be pushed around to save money. And if a cheaper flow of the same size exists, the difference of the two flows splits into cycles, one of which is negative. Pushing along a *shortest* path keeps all corrected prices ≥ 0: used edges have corrected price 0, so their backward edges do too. So no negative cycle can appear.

    **Costs only grow:** the path prices never fall from round to round. So the total cost is convex in the amount. If you are free to choose the amount, stop when `height[end]` reaches 0 or your reward per unit.

    **Cost:** F rounds of Dijkstra, O(F · m log n) for a total flow of F. For large F this is not polynomial in the input length. It fits when F is the number of people or jobs.

    **Integrality:** with whole capacities every path pushes a whole number. So the result never splits a person. You do not have to demand it.

    **Negative prices at the start:** compute the first heights with Bellman–Ford, or in topological order if the network has no cycles.

    **Alternative:** the Hungarian method solves the pure one-to-one assignment in O(n³) with less memory. The flow model also handles capacities, optional jobs and several layers.

    **Languages:** prices and heights add up, so use 64-bit integers. In C++ and Rust store edges in one array, and the partner of edge e is e ⊕ 1.
    """,
    code=C1,
    lines={
        at(C1, "for v, w, free, cost in"): "Every road gets a partner with no room and the opposite price. The partners sit next to each other, so `e ^ 1` switches between them.",
        at(C1, "new = d + price[e]"): "The corrected price. Without the heights Dijkstra would meet −1 on the way back to Ada.",
        at(C1, "height[v] += dist[v]"): "Now the height is the true distance from the start. Nodes that were not reached can never be reached later, so they do not matter.",
        at(C1, "room[e ^ 1] += push"): "This opens the way back. Without this line, the first decision is final.",
        at(C1, "total + push * height[t]"): "The true price per unit of this path, not the corrected one.",
    },
    predict=("Ben now asks only 5 for the contract. What does the second path look like, and what is the total?",
             "Ben → contract costs 5, the detour over Ada costs 4. The detour still wins, and the total is 5."),
    blanks=[(at(C1, "for v, w, free, cost in"), "(b, a, 0, -p)", "What does the partner edge look like at the beginning?"),
            (at(C1, "new = d + price[e]"), "height[v] - height[w]", "How is the price corrected?"),
            (at(C1, "room[e ^ 1] += push"), "room[e ^ 1] += push", "How do you make a decision reversible?")],
    mistake=(C1.replace("            room[e ^ 1] += push\n", ""),
             "It finds the paths Ada–letter for 1 and Ben–contract for 9, total 10. The first choice can no longer be changed.",
             "Give the pushed amount to the partner edge. Then a later path can take the decision back and get the price refunded."),
    checks=[
        ("You may leave jobs undone, and every finished job earns 6. When do you stop?",
         ["After the first path", "As soon as the next path costs 6 or more", "When no path is left"], 1,
         "Path prices never fall. Once one unit costs more than it earns, all later ones do too. At exactly 6 it makes no difference."),
        ("Why is the result a whole number of units on every edge?",
         ["Because it is rounded", "Because all capacities are whole, so every path pushes a whole amount", "It is not guaranteed"], 1,
         "The smallest room on a path is a whole number at every step."),
        ("What does the backward edge of a road with price 7 cost?", ["7", "0", "−7"], 2,
         "Taking a unit back refunds its price."),
    ],
    exit="B11-E01", transfer="B11-E13", prereqs=["B09-L05", "B06-L01", "B08-L04"],
    card=("How do you keep Dijkstra usable in min-cost flow although backward edges have negative prices?",
          "Use corrected prices p + height[a] − height[b], where the heights are the true distances from the last round. They are never negative on residual edges."),
    glossary={"residual network": "the edges that can still take flow, plus backward edges that can take flow back",
              "potential": "a number per node that corrects edge prices without changing which path is cheapest"},
)

C2 = """
parent = [0, 0, 1, 1, 2, 2, 4, 3, 5, 8]
children = [[] for _ in parent]
for v in range(2, 10):
    children[parent[v]].append(v)
depth, enter, stack = [0] * 10, [0] * 10, [1]
clock = 0
while stack:
    v = stack.pop()
    enter[v], clock = clock, clock + 1
    for w in reversed(children[v]):
        depth[w] = depth[v] + 1
        stack.append(w)

def meeting_point(a, b):
    while a != b:
        if depth[a] < depth[b]:
            a, b = b, a
        a = parent[a]
    return a

def small_tree(marked):
    nodes = sorted(marked, key=lambda v: enter[v])
    nodes += [meeting_point(a, b) for a, b in zip(nodes, nodes[1:])]
    nodes = sorted(set(nodes), key=lambda v: enter[v])
    edges = []
    for a, b in zip(nodes, nodes[1:]):
        up = meeting_point(a, b)
        edges.append((up, b, depth[b] - depth[up]))
    return nodes, edges

nodes, edges = small_tree([6, 7, 8])
print("nodes:", nodes)
for up, v, length in edges:
    print(f"{up} - {v}, length {length}")
print("total length:", sum(length for _, _, length in edges))
"""

lesson(
    id="B11-L02", title="Shrink the tree to the nodes that matter", skill="virtual-trees", minutes=38,
    objective="For a set of k marked nodes, build a tree with at most 2k − 1 nodes that keeps all their meeting points and distances, and run a tree DP on it.",
    retrieve=("How do you test with entry and exit times whether a is an ancestor of b?",
              "enter[a] ≤ enter[b] and exit[b] ≤ exit[a]. The subtree of a is one block in the order of entry."),
    first="""
    A tree has 9 nodes: 2 and 3 hang below 1, 4 and 5 below 2, 6 below 4, 8 below 5, 9 below 8, 7 below 3. The nodes 6, 7 and 8 are marked.

    Suppose somebody asks for the shortest network that connects the three. Which nodes matter? The marked ones, and the places where their ways meet: 6 and 8 meet at 2, and both meet 7 at 1. Nodes 4, 5 and 3 only lie *on* a way. They add length, nothing else. Node 9 is not needed at all.

    So you can draw a small tree: 1–2 with length 1, 2–6 with length 2, 2–8 with length 2, 1–7 with length 2. This is the **virtual tree** of the three nodes.

    One question about 3 nodes in a tree of 200,000 should not cost 200,000 steps. With the small tree it costs about 5.
    """,
    build="""
    **Which meeting points are needed?** For k nodes there are k(k − 1)/2 pairs. But if you sort the marked nodes by entry time, the meeting points of *neighbours* in this order are enough.

    For {6, 7, 8} the entry order is 1, 2, 4, 6, 5, 8, 9, 3, 7. So the sorted list is 6, 8, 7.

    | Neighbours | Meeting point |
    |---|---|
    | 6, 8 | 2 |
    | 8, 7 | 1 |

    Add them, remove duplicates and sort again: 1, 2, 6, 8, 7. At most k + (k − 1) nodes.

    **Which node hangs below which?** Go through the new list. The parent of a node b is the meeting point of b and the node before it.

    | Node | Node before | Parent | Length |
    |---|---|---|---|
    | 2 | 1 | 1 | 1 |
    | 6 | 2 | 2 | 2 |
    | 8 | 6 | 2 | 2 |
    | 7 | 8 | 1 | 2 |

    **Invariant:** parents come before their children in the list. So a DP from the leaves up is a loop over the list, backwards.

    1. Once: entry times, depths (or weighted distances) and a fast method for meeting points.
    2. Per question: sort, add neighbour meeting points, remove duplicates, sort.
    3. Connect each node to its parent. Run the DP. The answer must take the edge lengths into account.
    """,
    reason="""
    **Neighbours suffice:** let a and b be marked, with m their meeting point, below different children of m. In entry order, the subtrees of these children are separate blocks. So somewhere between a and b two neighbours x, y lie in different child blocks of m, or one of them is m itself. Their meeting point is m.

    **The parent rule:** the list is closed under meeting points. Let u be the meeting point of b and its predecessor a. Then u is in the list. If some node p of the list were on the way strictly between u and b, it would enter after a and before b, so it would stand between them. That is impossible.

    **Cost:** O(k log k) per question for sorting, plus k meeting points. If Σk ≤ 2·10⁵, all questions together cost O((n + Σk) log n).

    **Warning about edge data:** an edge of the small tree stands for a whole way. If the task needs its smallest edge, its sum or the number of nodes on it, you must be able to read that from precomputed data, for example prefix sums or doubling tables.

    **When a marked node is above another one:** then their meeting point is the marked node itself. It must not appear twice, or its value is counted twice.

    **Do not clean up globally.** Resetting arrays of size n for each question brings back the n · q cost. Reset only the nodes of the list.

    **Alternative:** for "total length of the network" alone you need no tree. Go around the sorted marked nodes in a circle and add neighbour distances. The sum is twice the length.

    **Languages:** sorting by a key array is the same in all three. In C++ avoid creating a new `vector<vector<int>>` per question.
    """,
    code=C2,
    lines={
        at(C2, "enter[v], clock = clock"): "The position in the walk. Subtrees become blocks, and this makes neighbours meaningful.",
        at(C2, "def meeting_point"): "The slow way, good enough for 9 nodes. For real limits use doubling or a sparse table.",
        at(C2, "nodes = sorted(marked"): "Sort by entry time, not by node number. The proof about neighbours needs this order.",
        at(C2, "nodes = sorted(set(nodes)"): "Two pairs may meet at the same node, and a marked node may be a meeting point itself. Each must appear once.",
        at(C2, "up = meeting_point(a, b)", 1): "For neighbours in the finished list this is the parent of the later one.",
    },
    predict=("The marked nodes are 2 and 8. Which nodes does the small tree have?",
             "Only 2 and 8. They meet at 2, which is marked already."),
    blanks=[(at(C2, "nodes = sorted(marked"), "enter[v]", "In which order are neighbours enough?"),
            (at(C2, "nodes = sorted(set(nodes)"), "set(nodes)", "What could be in the list twice?"),
            (at(C2, "edges.append"), "depth[b] - depth[up]", "How long is the way that this edge stands for?")],
    mistake=(C2.replace("nodes = sorted(marked, key=lambda v: enter[v])", "nodes = sorted(marked)"),
             "Node 2 is missing in the list, and the edge 2 – 8 starts at a node that the small tree does not have. Sorted by number, the neighbours are 6, 7 and 7, 8. Both pairs meet at node 1, so the meeting point of 6 and 8 is missed. The total length is right only by luck. A DP on this tree would lose everything below 2.",
             "Sort by entry time. The numbers of the nodes say nothing about their place in the tree."),
    checks=[
        ("How many nodes can the small tree of 5 marked nodes have at most?", ["5", "9", "10", "15"], 1,
         "5 marked ones and at most 4 meeting points of neighbours."),
        ("You want the smallest toll on the way between two nodes of the small tree. What do you do?",
         ["Read it from the small tree directly", "Precompute minima over upward jumps in the full tree", "It cannot be found"], 1,
         "The small tree knows only which ways exist. What happens along a way comes from data about the full tree."),
        ("After each question you fill an array of length n with zeros. What is wrong?",
         ["Nothing", "It costs n steps per question, which destroys the saving", "The array is too small"], 1,
         "With 10⁵ questions about two nodes each, this alone costs 2·10¹⁰ steps."),
    ],
    exit="B11-E02", transfer="B11-E14", prereqs=["B07-L03", "B07-L02"],
    card=("How do you build the virtual tree of k marked nodes?",
          "Sort by entry time, add the meeting points of neighbours, remove duplicates, sort again. The parent of each node is its meeting point with the node before it."),
    glossary={"virtual tree": "the small tree of the marked nodes and their meeting points",
              "entry time": "the position at which a depth-first walk first reaches a node"},
)

C3 = """
from fractions import Fraction

LIMIT = 8

def times(a, b):
    out = [0] * (LIMIT + 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b[:LIMIT + 1 - i]):
            out[i + j] += x * y
    return out

def by_product(limits):
    total = [1] + [0] * LIMIT
    for top in limits:
        total = times(total, [int(top is None or k <= top) for k in range(LIMIT + 1)])
    return total

def by_logarithm(limits):
    # each kind of fruit gives (1 - x^(top + 1)) / (1 - x)
    s = [0] * (LIMIT + 1)
    for k in range(1, LIMIT + 1):
        s[k] += len(limits)
    for top in limits:
        if top is not None:
            for k in range(top + 1, LIMIT + 1, top + 1):
                s[k] -= top + 1
    a = [Fraction(1)]
    for n in range(1, LIMIT + 1):
        a.append(sum(s[k] * a[n - k] for k in range(1, n + 1)) / n)
    return [int(x) for x in a]

fruit = [2, 1, None]
print("pieces:      ", list(range(LIMIT + 1)))
print("by product:  ", by_product(fruit))
print("by logarithm:", by_logarithm(fruit))
"""

lesson(
    id="B11-L03", title="Let a polynomial do the counting", skill="generating-functions", minutes=42,
    objective="Translate a counting problem into a product of series, simplify the product, and read off its coefficients faster than by adding one factor at a time.",
    retrieve=("Two lists count how many ways there are to reach each total with starters and with mains. How do you combine them?",
              "By convolution: position s of the result is Σ a[i]·b[s − i]. It is the product of the two polynomials."),
    first="""
    A bag may contain at most 2 apples, at most 1 pear and any number of plums. How many different bags hold exactly 3 pieces?

    Write each kind as a sum of powers. The power says how many pieces you take:

    - apples: 1 + x + x²
    - pears: 1 + x
    - plums: 1 + x + x² + x³ + …

    Multiply them. A term x³ arises exactly when the three exponents add up to 3, for example x² · 1 · x: two apples, no pear, one plum. So the coefficient of x³ counts the bags. It is 6.

    The product is called the **generating function** of the problem. The x is never replaced by a number. It is a clothes line on which the counts hang in order.
    """,
    build="""
    **A dictionary from words to series:**

    | Rule | Series | Short form |
    |---|---|---|
    | any number | 1 + x + x² + … | 1/(1 − x) |
    | at most u | 1 + … + xᵘ | (1 − xᵘ⁺¹)/(1 − x) |
    | at least l | xˡ + xˡ⁺¹ + … | xˡ/(1 − x) |
    | a multiple of d | 1 + x^d + x^2d + … | 1/(1 − x^d) |
    | one of m colours per piece, or none | 1 + m·x | |

    "And" is a product. "Either–or, never both" is a sum.

    **Two cheap operations.** Dividing by 1 − x turns a list into its running sums. Multiplying by 1 − x^d subtracts the list shifted by d.

    **Many factors at once.** Suppose A is a product of 200,000 factors. Take the logarithm, differentiate and multiply by x. The product becomes a sum:

    x·A′/A = Σ x·F′/F over all factors F. Call the right side S.

    - F = 1/(1 − x^d) gives d·(x^d + x^2d + x^3d + …)
    - F = 1 − x^d gives the same with a minus sign.

    Then x·A′ = S·A. Compare the coefficients of xⁿ: **n·a(n) = s(1)·a(n − 1) + s(2)·a(n − 2) + … + s(n)·a(0)**, with a(0) = 1.

    For the bag: three factors 1/(1 − x) add 3 to every s(k). The factor 1 − x³ subtracts 3 at k = 3, 6, … . The factor 1 − x² subtracts 2 at k = 2, 4, 6, … . So s = 3, 1, 0, 1, …, and a(1) = 3, a(2) = (3·3 + 1·1)/2 = 5, a(3) = (3·5 + 1·3 + 0)/3 = 6.
    """,
    reason="""
    **Correct product:** expanding the product means choosing one term from each factor. Choices and bags correspond one to one, and the exponent is the number of pieces.

    **Is this legal with infinite sums?** Yes. The coefficient of xⁿ uses only finitely many terms of each factor. Convergence plays no role. A series has an inverse exactly when its constant term is not 0 (modulo a prime: not divisible by the prime).

    **Cost up to degree N with K factors:** multiplying one by one costs O(K·N), even with running sums. The logarithm costs O(K + N log N) for S, since the multiples of all d up to N are N/1 + N/2 + …, and O(N²) for the recurrence. K no longer multiplies N.

    **Division by n:** modulo a prime p this needs n < p. For a composite modulus it can fail.

    **Counterexample for a wrong dictionary entry:** "at most u" is not (1 − xᵘ)/(1 − x). For u = 1 that would be just 1, no choice at all.

    **When objects are labelled:** if the pieces are different persons, use coefficients divided by n!. Then the product counts how the persons are divided among the groups. This is the exponential version.

    **Alternatives:** inclusion–exclusion gives the same terms as expanding the numerators. A DP over kinds is easier to extend with odd conditions, but slower. With NTT, exponentials of series cost O(N log N).

    **Languages:** the inner sum adds up to N products. In C++ and Rust reduce each product, or collect in 128 bits. In Python `sum(map(mul, …))` with one reduction at the end is fast.
    """,
    code=C3,
    lines={
        at(C3, "int(top is None or k <= top)"): "The series of one kind of fruit: a 1 for every allowed number of pieces.",
        at(C3, "s[k] += len(limits)"): "Every factor 1/(1 − x) contributes 1 to each power from x¹ on.",
        at(C3, "range(top + 1, LIMIT + 1, top + 1)"): "The factor 1 − x^(top + 1) touches only the multiples of top + 1.",
        at(C3, "s[k] -= top + 1"): "The weight is the exponent itself. It comes from the derivative.",
        at(C3, "/ n)"): "The derivative put a factor n in front of a(n). Divide it out. The result is always whole.",
    },
    predict=("Only plums are left, no limit. What are s and a?",
             "s(k) = 1 for all k ≥ 1. Then n·a(n) = a(0) + … + a(n − 1), so a(n) = 1 for all n."),
    blanks=[(at(C3, "range(top + 1, LIMIT + 1, top + 1)"), "top + 1, LIMIT + 1, top + 1", "Which powers does the limit influence?"),
            (at(C3, "s[k] -= top + 1"), "top + 1", "What weight does the factor 1 − x^d have?"),
            (at(C3, "/ n)"), "s[k] * a[n - k]", "What is multiplied when you compare the coefficients of xⁿ?")],
    mistake=(C3.replace("for k in range(top + 1, LIMIT + 1, top + 1):\n                s[k] -= top + 1", "for k in range(top, LIMIT + 1, top):\n                s[k] -= top"),
             "The second list starts 1, 2, 2, 2 and disagrees with the direct product. This version allows at most 1 apple and no pear.",
             "\"At most u\" has u + 1 allowed values. The first forbidden power is x^(u + 1)."),
    checks=[
        ("Which series counts ways to pay n cents with coins of 1, 2 and 5 cents, order not important?",
         ["(1 + x + x² + x⁵)ⁿ", "1/((1 − x)(1 − x²)(1 − x⁵))", "1/(1 − x − x² − x⁵)"], 1,
         "Each coin kind may be used any number of times. The third one counts *ordered* sequences of coins."),
        ("What does dividing by (1 − x)² do to a list?",
         ["It shifts it by two", "It takes running sums twice", "It squares the entries"], 1,
         "Each division by 1 − x is one running sum."),
        ("Why may you work with 1 + x + x² + … although it diverges for x = 2?",
         ["Because x is assumed to be small", "Because x is never given a value, and each coefficient depends on finitely many terms"], 1,
         "These are formal series. Only the coefficients exist."),
    ],
    exit="B11-E03", transfer="B11-E15", prereqs=["B10-L03", "B06-L05", "B08-L06"],
    card=("How do you get the coefficients of a product of very many simple factors?",
          "Use x·A′ = S·A, where S is the sum of x·F′/F. This gives n·a(n) = Σ s(k)·a(n − k). A factor (1 − x^d)^±1 only touches multiples of d in S."),
    glossary={"generating function": "a series whose coefficient of xⁿ is the n-th number of a counting problem",
              "formal series": "a power series used only for its coefficients, without putting in a value for x"},
)

C4 = """
from heapq import heappush, heappop, heappushpop

def cheapest_stairs(heights):
    left = []
    cost = 0
    limit = []
    for a in heights:
        heappush(left, -a)
        top = -heappushpop(left, -a)
        cost += top - a
        limit.append(-left[0])
        print(f"height {a}: cost so far {cost}, corners {sorted(-x for x in left)}")
    for i in range(len(limit) - 2, -1, -1):
        limit[i] = min(limit[i], limit[i + 1])
    return cost, limit

heights = [3, 1, 2, 5, 4, 3, 3]
cost, stairs = cheapest_stairs(heights)
print("cost", cost, "stairs", stairs)
print("check", sum(abs(a - b) for a, b in zip(heights, stairs)))
"""

lesson(
    id="B11-L04", title="Store only the corners of a cost function", skill="slope-trick", minutes=45,
    objective="Represent a convex cost function by the places where its slope changes, and update it with a heap when a new term |x − a| arrives or a minimum over earlier values is taken.",
    retrieve=("What does it mean that a function is convex?",
              "Its slope never decreases from left to right. For such a function every local minimum is a global one."),
    first="""
    The stones of a path have the heights 3, 1, 2. You want heights that never go down. Raising or lowering a stone by 1 costs 1. What is the cheapest change?

    Let f(x) be the lowest cost if the *last* stone so far ends at height x. After the first stone, f(x) = |x − 3|. This function has infinitely many values, but you can describe it with one number: it bends at 3.

    Since the path may not go down, "last stone at height *at most* x" is what the next stone wants to know. That turns the right side of the V into a flat line. The function now falls with slope −1 up to 3 and is flat afterwards.

    A second stone adds |x − 1|. The slope changes at 1 (by 2) and at 3 (by 1). Three corners describe the whole function: 1, 1, 3. We store **corners**, not values.
    """,
    build="""
    Keep the falling part of the function: a collection of corners. Right of the largest corner the function is flat, and its value there is the lowest cost. At each corner, from right to left, the slope gets steeper by 1.

    A new stone of height a, seen on this picture:

    1. Add |x − a|. To the left of a the slope falls by 1, to the right it rises by 1. So the corner a appears **twice**.
    2. Now the slope right of the largest corner is +1. "At most x" makes this part flat again. So the largest corner disappears.
    3. If the largest corner was top ≥ a, the lowest cost grows by top − a. Otherwise by 0.

    | Stone | Corners after adding a twice | Removed | Extra cost | Corners |
    |---|---|---|---|---|
    | 3 | 3, 3 | 3 | 0 | 3 |
    | 1 | 1, 1, 3 | 3 | 3 − 1 = 2 | 1, 1 |
    | 2 | 1, 1, 2, 2 | 2 | 0 | 1, 1, 2 |
    | 5 | 1, 1, 2, 5, 5 | 5 | 0 | 1, 1, 2, 5 |
    | 4 | 1, 1, 2, 4, 4, 5 | 5 | 5 − 4 = 1 | 1, 1, 2, 4, 4 |

    **Invariant:** after i stones the corners describe g(x) = lowest cost of the first i stones if all of them end at height at most x.

    A heap that gives the largest corner is all you need. The heights themselves come from the largest corner after each step: go backwards and take the minimum with the next one.
    """,
    reason="""
    **Convexity survives:** |x − a| is convex, sums of convex functions are convex, and so is the minimum over all values up to x. So slopes are always ordered, and a heap can hold the corners.

    **The extra cost:** let top be the largest corner before the new stone. For a ≥ top the minimum of g + |x − a| lies at x = a, with no extra cost. For a < top, look at the part between a and top. There g falls with slope −1 or steeper, and |x − a| rises with slope +1. So the sum does not rise before top, and right of top it does. The new minimum is reached at x = top, and it is top − a more than before.

    **Cost:** O(n log n) time and O(n) memory. The direct DP over all heights costs n times the number of different heights.

    **Other operations on the same picture:**

    - "The next stone may be up to d higher": all corners on the right side move by d. Keep one number that is added to all of them, instead of changing each.
    - "Raising costs 3, lowering costs 1": the corner a appears with multiplicity 3 + 1. Store pairs (corner, multiplicity).
    - Two-sided limits need two heaps, one for the falling and one for the rising part.

    **When it fails:** a fixed fee per changed stone is not convex. Then there are no ordered slopes, and you need another method.

    **Alternative:** isotonic regression with a stack of blocks and medians. It gives the same stairs and needs mergeable medians.

    **Languages:** Python's heap returns the smallest entry, so store negative values. Rust's `BinaryHeap` and C++'s `priority_queue` return the largest.
    """,
    code=C4,
    lines={
        at(C4, "heappush(left, -a)"): "The first copy of the new corner. Negative, because Python's heap gives the smallest value.",
        at(C4, "top = -heappushpop(left, -a)"): "The second copy goes in, the largest corner comes out. This makes the right side flat again.",
        at(C4, "cost += top - a"): "If the new stone is the highest, top equals a and nothing is added.",
        at(C4, "limit.append(-left[0])"): "The best height for this stone if nothing came after it.",
        at(C4, "limit[i] = min(limit[i], limit[i + 1])"): "A stone may not be higher than the next one, so going backwards the limits are taken over.",
    },
    predict=("Look at the last line of the table. Suppose the next stone has height 0. What is the extra cost?",
             "The largest corner is 4, so the extra cost is 4 − 0 = 4."),
    blanks=[(at(C4, "top = -heappushpop(left, -a)"), "heappushpop(left, -a)", "The corner enters a second time. What leaves?"),
            (at(C4, "cost += top - a"), "top - a", "How far is the new stone below the highest corner?"),
            (at(C4, "limit[i] = min(limit[i], limit[i + 1])"), "min(limit[i], limit[i + 1])", "How does the next stone restrict this one?")],
    mistake=(C4.replace("top = -heappushpop(left, -a)", "top = -left[0]\n        if top > a:\n            heappop(left)"),
             "It stores each corner only once and reports cost 4. The stairs it prints cost 5, and that is the true minimum. After the first of the last two stones the corner at 4 is gone, so the very last stone seems to be free.",
             "The slope of |x − a| changes from −1 to +1, that is by 2. The corner must be stored twice before the largest one is removed."),
    checks=[
        ("Lowering a stone costs 2 per unit, raising it costs 5. How often is the corner stored?", ["2 times", "5 times", "7 times"], 2,
         "The slope changes from −5 on the left to +2 on the right."),
        ("The heights must be *strictly* increasing whole numbers. What do you do?",
         ["Use a different algorithm", "Subtract i from the i-th height and ask for stairs that never go down", "Store each corner three times"], 1,
         "b(i) < b(i + 1) for whole numbers is the same as b(i) − i ≤ b(i + 1) − (i + 1)."),
        ("Which cost cannot be treated this way?",
         ["(x − a)²·2", "|x − a| + |x − b|", "0 if x = a, otherwise 1"], 2,
         "A fixed fee is not convex. The square is convex, but its slope changes everywhere, so it needs another representation of the slopes."),
    ],
    exit="B11-E04", transfer="B11-E16", prereqs=["B10-L05", "B06-L06"],
    card=("How is |x − a| added to a stored convex function whose right side must stay flat?",
          "Insert the corner a twice into the heap and remove the largest corner. The minimum grows by (largest corner − a)."),
    glossary={"corner": "a place where the slope of a piecewise linear function changes",
              "convex": "with a slope that never decreases from left to right"},
)

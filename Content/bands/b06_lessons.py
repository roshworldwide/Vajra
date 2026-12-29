from authoring import lesson

lesson(
    id="B06-L01", title="Cheapest route when steps have prices", skill="dijkstra", minutes=30,
    objective="Pick the right shortest-path tool from the edge costs alone, run Dijkstra by hand, and say when a cheapest route does not exist.",
    retrieve=("BFS finds the fewest edges. What does it silently assume about the edges?",
              "That every edge costs the same. The queue then holds nodes in order of cost without any extra work."),
    first="""
    Picture water let into pipes at point A. A→B is 4 metres, A→C is 1 metre, C→B is 2 metres. Water moves one metre per second. C gets wet at second 1. B gets wet at second 3, through C, not at second 4 through the direct pipe.

    The next place to get wet is always the nearest dry one. Once a place is wet, its time never improves. We call such a place **settled**. That is the whole idea: settle places in order of distance.

    The picture stops working when a pipe has a negative length. Water cannot arrive before it left. A route with a refund can become cheaper after you thought it was finished, and then "nearest first" settles places too early.
    """,
    build="""
    **Input:** a graph, a cost per edge, a start. **Output:** the cheapest total to every node. The costs decide the tool.

    | Edge costs | Tool | Work |
    |---|---|---|
    | all equal | BFS | O(n + m) |
    | only 0 and 1 | 0–1 BFS: free edges go to the front of a deque | O(n + m) |
    | any, but none negative | Dijkstra with a heap | O((n + m) log n) |
    | some negative | Bellman–Ford: n − 1 rounds, plus one to detect a cycle | O(n · m) |

    Dijkstra on `tolls` (A→B 4, A→C 1, C→B 2, B→D 1):

    | Popped | Action | Labels now |
    |---|---|---|
    | A, 0 | settle | B 4, C 1 |
    | C, 1 | settle | B 3 |
    | B, 3 | settle | D 4 |
    | B, 4 | old copy, skip | no change |
    | D, 4 | settle | no change |

    **Invariant:** when a node is settled, its label is its true distance.

    1. Label the start 0 and push it.
    2. Pop the smallest label. Skip it if that node is settled.
    3. Settle it. For each edge, if going through this node is cheaper, lower the label and push it.
    4. Repeat until the heap is empty.

    BFS on the same graph reaches B in one edge and D in two, a route that costs 5. The cheapest route to D uses three edges and costs 4.
    """,
    reason="""
    **Correct when no cost is negative:** suppose v is popped with label d. Any other route to v leaves the settled area through some unsettled node whose label is at least d. The rest of that route costs at least 0. So no route beats d.

    **One negative edge breaks this.** In `refund`, B is settled at 2. Later C, settled at 3, offers B for 3 − 2 = 1. Too late. If you drop the settled set and let nodes be reopened, the answers here become right again, but the time guarantee is gone, and with a negative cycle the loop never ends.

    **A reachable negative cycle breaks the question itself.** In `loop`, the lap B→C→B costs −1. Each lap makes B, C and D cheaper, so there is no smallest total for them. A is still 0. A negative cycle that the start cannot reach harms nothing. Bellman–Ford detects the reachable kind: a cheapest route without cycles has at most n − 1 edges, so an improvement in round n proves a negative cycle.

    **Cost:** each edge pushes at most one entry, so the heap holds O(m) entries. With 2·10⁵ edges that is a few million steps.

    **Languages:** Python's `heapq` pops the smallest. C++ `priority_queue` and Rust `BinaryHeap` pop the largest, so use `greater<>` or `Reverse`. In fixed-width integers, "infinity + (−2)" is smaller than infinity and looks like an improvement. Skip unreachable nodes before relaxing.
    """,
    code="""
    import heapq
    from collections import deque
    from math import inf

    def zero_one(adj, s):
        dist = {v: 0 if v == s else inf for v in adj}
        queue = deque([s])
        while queue:
            v = queue.popleft()
            for w, cost in adj[v]:
                if dist[v] + cost < dist[w]:
                    dist[w] = dist[v] + cost
                    queue.append(w) if cost else queue.appendleft(w)
        return dist

    def dijkstra(adj, s):
        dist = {v: 0 if v == s else inf for v in adj}
        heap, settled = [(0, s)], set()
        while heap:
            d, v = heapq.heappop(heap)
            if v in settled:
                continue
            settled.add(v)
            for w, cost in adj[v]:
                if w not in settled and d + cost < dist[w]:
                    dist[w] = d + cost
                    heapq.heappush(heap, (dist[w], w))
        return dist

    def bellman_ford(adj, s):
        dist = {v: 0 if v == s else inf for v in adj}
        for _ in adj:
            before = dict(dist)
            for v in adj:
                for w, cost in adj[v]:
                    dist[w] = min(dist[w], dist[v] + cost)
        return "no answer: negative cycle" if dist != before else dist
    steps = {"A": [("B", 1), ("C", 0)], "B": [("D", 1)], "C": [("B", 0)], "D": []}
    tolls = {"A": [("B", 4), ("C", 1)], "B": [("D", 1)], "C": [("B", 2)], "D": []}
    refund = {"A": [("B", 2), ("C", 3)], "B": [("D", 1)], "C": [("B", -2)], "D": []}
    loop = {"A": [("B", 1)], "B": [("C", -2)], "C": [("B", 1), ("D", 5)], "D": []}
    print("steps ", zero_one(steps, "A"))
    print("tolls ", dijkstra(tolls, "A"))
    print("refund", dijkstra(refund, "A"), "but truly", bellman_ford(refund, "A"))
    print("loop  ", bellman_ford(loop, "A"))
    """,
    lines={
        11: "Relabel whenever the new cost is lower, even if the node was seen before. A BFS-style \"seen once, never again\" test gives B = 1 in `steps` instead of 0.",
        13: "A free edge keeps the same distance, so its node belongs with the current front. Always using `append` breaks the order of the deque.",
        21: "The heap can hold several labels for one node. Only the first one popped counts. Without this test old copies repeat all their work.",
        23: "This is the promise \"never cheaper later\". It is safe only when no edge is negative.",
        36: "One full round tries every edge once. After round k, every route with at most k edges has been considered.",
        37: "The loop runs n rounds, one more than any cycle-free route needs. A change in the last round means a negative cycle can be reached.",
    },
    predict=("In `refund`, A→B costs 2, A→C costs 3, C→B costs −2. What does `dijkstra` print for B, and what is the true cheapest cost?",
             "It prints 2, because B is settled before C is popped. The true cost is 3 − 2 = 1, through C."),
    blanks=[(13, "queue.appendleft(w)", "Where does a node go when the step was free?"),
            (21, "v in settled", "How do you recognise an old copy?"),
            (37, "dist != before", "What does the extra round tell you?")],
    mistake=("""
    import heapq
    from math import inf

    def dijkstra(adj, s):
        dist = {v: 0 if v == s else inf for v in adj}
        heap, seen = [(0, s)], {s}
        while heap:
            d, v = heapq.heappop(heap)
            for w, cost in adj[v]:
                if w not in seen:
                    seen.add(w)
                    dist[w] = d + cost
                    heapq.heappush(heap, (dist[w], w))
        return dist

    tolls = {"A": [("B", 4), ("C", 1)], "B": [("D", 1)], "C": [("B", 2)], "D": []}
    print("tolls ", dijkstra(tolls, "A"))
    """, "It prints B = 4 and D = 5. B is marked the first time it is *seen*, so the cheaper offer from C is ignored.",
             "Marking on push is right for BFS, where the first sighting is the cheapest. With prices, mark a node when it is *popped*."),
    checks=[
        ("Every edge costs 0 or 1 and n = 10⁶. Which tool does the least work and is still correct?",
         ["Plain BFS", "0–1 BFS with a deque", "Bellman–Ford"], 1,
         "Plain BFS ignores the difference between 0 and 1. The deque keeps nodes in cost order for free, without a heap."),
        ("A graph has a negative cycle, but no route from the start touches it. What follows?",
         ["All distances are undefined", "Distances from the start are still well defined", "Dijkstra is safe to use"], 1,
         "Only cycles you can reach matter. Dijkstra may still fail if other reachable edges are negative."),
        ("You add 10 to every edge to remove negative costs, then run Dijkstra. Why is that wrong?",
         ["It is too slow", "Routes with more edges are charged more, so the ranking changes", "The heap overflows"], 1,
         "A route with 5 edges gains 50 and a route with 1 edge gains 10. The cheapest route can change."),
    ],
    exit="B06-E01", transfer="B06-E19", prereqs=["B05-L01"],
    card=("Edge costs are: all equal / 0 or 1 / nonnegative / possibly negative. Name the tool for each.",
          "BFS / 0–1 BFS with a deque / Dijkstra with a heap / Bellman–Ford, which also detects a reachable negative cycle."),
    glossary={"settled": "a node whose shortest distance is final", "relax": "lower a node's label if a new route to it is cheaper",
              "negative cycle": "a loop whose edge costs add up to less than zero"},
)

lesson(
    id="B06-L02", title="Join groups, connect everything cheaply", skill="dsu-mst", minutes=25,
    objective="Track which nodes are already connected while links are added, and use that to choose the cheapest set of links that connects everything.",
    retrieve=("A graph has n nodes and is connected with no cycle. How many edges does it have?",
              "n − 1. One edge fewer leaves it in pieces. One more closes a cycle."),
    first="""
    At a party people form groups. Each group picks one **representative**. To learn whether two people are in the same group, ask each one "who represents you?" and follow the answers until someone names themselves. Ana says Ben, Ben says Ben. Carl says Dia, Dia says Dia. Different representatives, different groups.

    When Ana and Carl shake hands, the groups merge: Dia now points to Ben. Nobody else changes. Next time Carl asks, he hears Dia, then Ben.

    This structure is called a **disjoint set union**, or DSU. The picture stops working when somebody wants to leave. A DSU can merge groups, but it cannot split them.
    """,
    build="""
    **Input:** n nodes and links with costs. **Output:** the least total cost that connects all nodes, or none.

    `find(x)` returns the representative of x. `union` makes one representative point to the other.

    Take the links in order of cost. Accept a link only if its ends are in different groups. This is Kruskal's method.

    | Link | Cost | Representatives | Action | Groups after |
    |---|---|---|---|---|
    | 1–2 | 1 | 1 and 2 | take | {1,2} {0} {3} {4} |
    | 3–4 | 2 | 3 and 4 | take | {1,2} {3,4} {0} |
    | 0–2 | 3 | 0 and 1 | take | {0,1,2} {3,4} |
    | 0–1 | 4 | 1 and 1 | skip | no change |
    | 2–3 | 7 | 1 and 3 | take | all joined |

    Total: 1 + 2 + 3 + 7 = 13.

    **Invariant:** two nodes have the same representative exactly when the accepted links connect them.

    1. Every node represents itself.
    2. Sort the links by cost.
    3. For each link, find both representatives. If they differ, merge the groups and add the cost.
    4. If n − 1 links were accepted, print the total. Otherwise the graph is in pieces.
    """,
    reason="""
    **Correct:** look at the moment link e joins groups X and Y. Take any cheapest network that agrees with all earlier choices but does not contain e. It must connect X to the rest somehow, so adding e closes a cycle, and that cycle leaves X through another link f. All cheaper links leaving X were already considered and none was accepted, so f costs at least as much as e. Swap f for e: still connected, not more expensive. So taking e is always safe.

    **Terminates:** the list of links is finite and each is handled once.

    **Cost:** sorting takes O(m log m). With path shortening and merging the smaller group into the larger, each `find` is close to constant. For m = 2·10⁵ the sort dominates.

    **Edge cases:** self-loops and repeated links are skipped, because both ends already share a representative. With n = 1 the answer is 0.

    **Alternative:** Prim's method grows one group using a heap. It avoids sorting, but Kruskal reuses the DSU you need for many other problems.

    **Languages:** a recursive `find` can go n levels deep before any shortening. Python stops at about 1000 levels, and C++ or Rust can overflow the stack. The loop version is safe in all three.
    """,
    code="""
    def find(parent, x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def cheapest_network(n, links):
        parent = list(range(n))
        size = [1] * n
        total = used = 0
        for cost, a, b in sorted(links):
            ra, rb = find(parent, a), find(parent, b)
            if ra == rb:
                print(f"skip {a}-{b}, already joined")
                continue
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
            total += cost
            used += 1
            print(f"take {a}-{b} for {cost}")
        return total if used == n - 1 else None

    links = [(4, 0, 1), (1, 1, 2), (3, 0, 2), (7, 2, 3), (2, 3, 4)]
    print("total", cheapest_network(5, links))
    """,
    lines={
        3: "Point x at its grandparent while walking up. The next search is shorter. The answer never changes.",
        12: "Always compare representatives. Two members of one group can have different parents.",
        13: "Same representative means a route already exists. Taking the link would pay for a cycle.",
        16: "Hang the smaller group under the larger. Every node then sits at depth O(log n).",
        18: "Only a representative may be redirected. Redirecting an ordinary member tears it out of its group.",
        23: "Fewer than n − 1 accepted links means some node stayed separate. Without this test you would print a total for a broken network.",
    },
    predict=("Links by cost are 1–2 (1), 3–4 (2), 0–2 (3), 0–1 (4), 2–3 (7). Which one is skipped?",
             "0–1. After 1–2 and 0–2 are taken, nodes 0 and 1 already have a route through 2."),
    blanks=[(3, "parent[parent[x]]", "Jump one level: whose parent do we want?"), (13, "ra == rb", "When is the link useless?"),
            (23, "used == n - 1", "How many links connect n nodes?")],
    mistake=("""
    def find(parent, x):
        while parent[x] != x:
            x = parent[x]
        return x

    def cheapest_network(n, links):
        parent = list(range(n))
        total = used = 0
        for cost, a, b in sorted(links):
            if find(parent, a) == find(parent, b):
                print(f"skip {a}-{b}, already joined")
                continue
            parent[b] = a
            total += cost
            used += 1
            print(f"take {a}-{b} for {cost}")
        return total if used == n - 1 else None

    links = [(4, 0, 1), (1, 1, 2), (3, 0, 2), (7, 2, 3), (2, 3, 4)]
    print("total", cheapest_network(5, links))
    """, "It takes all five links and prints `total None`. Setting `parent[2] = 0` pulls node 2 away from node 1, so 0–1 looks useful again.",
             "Link the representatives: `parent[rb] = ra`. Then the whole group moves, not one member."),
    checks=[
        ("Which question can a DSU *not* answer after many merges?",
         ["Are a and b in the same group?", "How large is a's group?", "Which route leads from a to b?"], 2,
         "It stores membership only. The pointers are not the original links."),
        ("All links have the same cost. How many cheapest networks can there be?",
         ["Exactly one", "Possibly several, all with the same total", "None"], 1,
         "Ties can be broken in different ways. Any connected choice of n − 1 links without a cycle has the same total here."),
        ("You need the network whose *largest* link is as small as possible. Does the same choice work?",
         ["Yes, the cheapest network also has the smallest possible largest link", "No, you need a different order"], 0,
         "Links are taken in increasing order, so the last accepted link is the first moment everything can be connected."),
    ],
    exit="B06-E02", prereqs=["B05-L02"],
    card=("What does a DSU store, and which operation can it not undo?",
          "Which nodes are connected, through a representative per group. It can merge groups but not split them."),
    glossary={"representative": "the one member that stands for a whole group", "spanning tree": "n − 1 edges that connect all n nodes without a cycle"},
)

lesson(
    id="B06-L03", title="Range sums that survive updates", skill="fenwick", minutes=25,
    objective="Answer range-sum questions while single values keep changing, both in O(log n), and explain why a plain prefix table is the wrong choice here.",
    retrieve=("You have prefix sums P with P[0] = 0. What is the sum of positions l to r?",
              "P[r] − P[l − 1]. Two lookups, whatever the length of the range."),
    first="""
    A shop writes its daily takings in a book. At the bottom of some pages it writes a subtotal: days 1–2, days 1–4, days 5–6, days 1–8. To learn the total of days 1–7 you add three notes: 1–4, 5–6 and day 7.

    Now day 3 was wrong. You fix day 3 and only the notes that include it: 1–4 and 1–8. Everything else stays.

    That is a **Fenwick tree**: a small set of overlapping subtotals. Few are needed for any question, and few change after any correction. The picture stops at the choice of pages. A shop picks them freely. Here the page number decides, through its lowest set bit.
    """,
    build="""
    **Input:** an array, then a mix of "add d to position i" and "sum of positions l to r". **Output:** the sums.

    Cell i stores the sum of the last `i & -i` positions ending at i. That number is the lowest set bit of i.

    | i | binary | `i & -i` | cell covers |
    |---|---|---|---|
    | 1 | 0001 | 1 | 1 |
    | 2 | 0010 | 2 | 1–2 |
    | 3 | 0011 | 1 | 3 |
    | 4 | 0100 | 4 | 1–4 |
    | 5 | 0101 | 1 | 5 |
    | 6 | 0110 | 2 | 5–6 |

    To read the prefix 1–5: take cell 5, drop the low bit, take cell 4, drop the low bit, stop at 0. To change position 3: fix cell 3, add the low bit, fix cell 4, add the low bit, 8 is past the end.

    **Invariant:** every cell always equals the current sum of its range.

    1. `add(i, d)`: while i ≤ n, add d to cell i, then i += lowest bit.
    2. `prefix(i)`: while i > 0, add cell i to the answer, then i −= lowest bit.
    3. Range l to r: `prefix(r) − prefix(l − 1)`.
    """,
    reason="""
    **Reading is correct:** cell i covers the last `i & -i` positions. Removing the low bit moves to the position just before that block. The blocks never overlap and end at position 1.

    **Updating is correct:** the cells that contain position i are exactly those met by repeatedly adding the low bit. Each step at least doubles the low bit, so it ends within log₂ n steps.

    **Static table or Fenwick tree?**

    | | Prefix table | Fenwick tree |
    |---|---|---|
    | Build | O(n) | O(n log n), or O(n) with care |
    | Range sum | O(1) | O(log n) |
    | Change one value | O(n) | O(log n) |

    If nothing changes, the table wins. With 10⁵ changes on 2·10⁵ values, rebuilding costs about 2·10¹⁰ steps. The Fenwick tree needs about 2·10⁶.

    **Edge case:** position 0. `0 & -0` is 0, so `add(0, d)` never ends. Shift to positions 1 to n.

    **Limits:** the range formula subtracts, so it works for sums and XOR, but not for minimum. You cannot subtract a minimum. A segment tree handles that.

    **Languages:** sums of 2·10⁵ values up to 10⁹ reach 2·10¹⁴. Use `long long` or `i64`. In Rust, `i & i.wrapping_neg()` gives the low bit of an unsigned index.
    """,
    code="""
    class Fenwick:
        def __init__(self, n):
            self.tree = [0] * (n + 1)

        def add(self, i, change):
            while i < len(self.tree):
                self.tree[i] += change
                i += i & -i

        def prefix(self, i):
            total = 0
            while i > 0:
                total += self.tree[i]
                i -= i & -i
            return total

    rain = [5, 2, 7, 1, 4, 3]
    sums = Fenwick(len(rain))
    for day, mm in enumerate(rain, start=1):
        sums.add(day, mm)
    print("days 2-5:", sums.prefix(5) - sums.prefix(1))
    sums.add(3, -4)
    print("day 3 corrected from 7 to 3")
    print("days 2-5:", sums.prefix(5) - sums.prefix(1))
    """,
    lines={
        3: "One extra cell, because positions start at 1. Cell 0 is never used.",
        8: "Move to the next larger block that contains this position. With `i += 1` every later cell would be touched and most would become wrong.",
        12: "Stop at 0, the empty prefix.",
        14: "Jump to the end of the block just before this one.",
        19: "`start=1` matters. Position 0 would make `add` loop forever.",
        21: "Subtract the prefix *before* the range. Using `prefix(2)` would lose day 2.",
        22: "`add` takes a change, not a new value. Going from 7 to 3 is a change of −4.",
    },
    predict=("After day 3 drops from 7 to 3, which cells among 1 to 6 change?",
             "Cells 3 and 4. From 3, add its low bit 1 to reach 4. From 4, add 4 to reach 8, which is past the end."),
    blanks=[(8, "i += i & -i", "Which larger block also contains this position?"), (14, "i -= i & -i", "Where does the previous block end?"),
            (22, "-4", "The value went from 7 to 3. What is the change?")],
    mistake=("""
    rain = [5, 2, 7, 1, 4, 3]
    prefix = [0]
    for mm in rain:
        prefix.append(prefix[-1] + mm)
    print("days 2-5:", prefix[5] - prefix[1])
    rain[2] = 3
    print("day 3 corrected from 7 to 3")
    print("days 2-5:", prefix[5] - prefix[1])
    """, "It prints 14 twice. The array was corrected, but the static prefix table still holds the old sums.",
             "Rebuild the table after every change (O(n) each time), or use a structure in which one change touches only O(log n) subtotals."),
    checks=[
        ("There are 10⁶ range-sum questions and no updates. What do you use?",
         ["A prefix table", "A Fenwick tree", "A loop over each range"], 0,
         "Nothing changes, so O(1) per question with O(n) setup is the best of the three."),
        ("Cell 12 (binary 1100) covers which positions?", ["1–12", "9–12", "11–12"], 1,
         "The lowest set bit of 12 is 4, so the cell covers the 4 positions ending at 12."),
        ("Why does `prefix(r) − prefix(l − 1)` have no version for minimum?",
         ["Minimum is slower to compute", "Knowing min(1..r) and min(1..l−1) does not determine min(l..r)", "Fenwick cells cannot store negative values"], 1,
         "With 1, 5, 9 both prefixes have minimum 1, and that says nothing about 5 and 9."),
    ],
    exit="B06-E03", prereqs=["B03-L05"],
    card=("When is a Fenwick tree better than a prefix-sum table, and when is it worse?",
          "Better when values change between questions: O(log n) for both. Worse when nothing changes: the table answers in O(1)."),
    glossary={"lowest set bit": "the smallest power of two in a number's binary form, `i & -i`", "static": "not changing after it is built"},
)

lesson(
    id="B06-L04", title="Choose items under a limit", skill="knapsack", minutes=25,
    objective="Build a table indexed by used capacity, decide take or skip for each item once, and explain why the loop direction matters.",
    retrieve=("In a one-dimensional DP, what two things must you state before writing any code?",
              "What a state means in words, and how a state is computed from smaller states."),
    first="""
    Your bag holds 6 kg. A tent weighs 3 kg and is worth 4 to you. A stove weighs 4 kg and is worth 5. A lamp weighs 2 kg and is worth 3.

    The lamp gives the most value per kilogram, then the tent. Taking those two gives 7 and leaves 1 kg empty. But stove plus lamp weighs exactly 6 and gives 8. Taking the best ratio first fails, because the empty kilogram is wasted.

    So ask one item at a time: take it or leave it? For each possible weight, remember only the best value so far. The picture stops at continuous goods. With sugar you can take half a bag and the ratio rule is right. A tent cannot be halved.
    """,
    build="""
    **Input:** items with weight and value, and a capacity. **Output:** the best total value.

    **State:** `best[c]` is the best value using the items seen so far with total weight at most c.

    | After | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
    |---|---|---|---|---|---|---|---|
    | nothing | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
    | tent (3, 4) | 0 | 0 | 0 | 4 | 4 | 4 | 4 |
    | stove (4, 5) | 0 | 0 | 0 | 4 | 5 | 5 | 5 |
    | lamp (2, 3) | 0 | 0 | 3 | 4 | 5 | 7 | 8 |

    For the lamp at c = 6: skip gives 5, take gives best[4] + 3 = 5 + 3 = 8.

    **Invariant:** while an item is processed from high c to low c, `best[c − weight]` still describes the items *before* it.

    1. Fill `best` with zeros.
    2. For each item, let c run from the capacity down to its weight.
    3. Set `best[c]` to the larger of `best[c]` and `best[c − weight] + value`.
    4. Print `best[capacity]`.

    If the bag must be *exactly* full, start with `best[0] = 0` and every other entry at minus infinity. An entry is then real only if some set of items weighs exactly c.
    """,
    reason="""
    **Correct:** the best set for capacity c either skips the current item, which is `best[c]` from before, or takes it, which leaves capacity c − weight for the earlier items. There is no third case, so the larger of the two is right.

    **Terminates:** two bounded loops.

    **Cost:** O(items · capacity) time and O(capacity) memory. With 100 items and capacity 10⁵ that is 10⁷ steps. This depends on the *size* of the capacity, not on its number of digits. For capacity 10⁹ the table is impossible, and you need another state, such as the least weight for each value.

    **Direction:** going up instead of down reads entries that already include the current item, so the item can be used again. That is a bug here. It is exactly what you want when each item is available without limit.

    **Alternative:** trying all subsets costs 2ⁿ. It is fine up to about 20 items and does not care how large the weights are.

    **Languages:** Python needs a second or more for 10⁷ steps in a plain loop. C++ and Rust need about ten milliseconds. In Rust, `c - weight` on `usize` panics or wraps below zero, so let the range start at the weight.
    """,
    code="""
    items = [("tent", 3, 4), ("stove", 4, 5), ("lamp", 2, 3)]
    capacity = 6
    best = [0] * (capacity + 1)
    print("start", best)
    for name, weight, value in items:
        for c in range(capacity, weight - 1, -1):
            take = best[c - weight] + value
            if take > best[c]:
                best[c] = take
        print(name, best)
    print("best value:", best[capacity])

    exact = [0] + [float("-inf")] * capacity
    for name, weight, value in items:
        for c in range(capacity, weight - 1, -1):
            exact[c] = max(exact[c], exact[c - weight] + value)
    print("exact fill:", exact)
    """,
    lines={
        3: "Zeros mean \"at most c\": an empty bag is allowed at every capacity.",
        6: "Go from high to low, so `best[c - weight]` has not seen this item yet. Going up would let one lamp count three times.",
        7: "Take the item: its value plus the best use of the remaining capacity.",
        8: "Skip is the default. Replace it only when taking is better.",
        13: "Minus infinity means \"impossible so far\". With zeros here, the program would claim that 1 kg can be filled exactly.",
        16: "Adding a value to minus infinity stays minus infinity, so impossible weights never become possible by accident.",
    },
    predict=("With the inner loop going upwards, how many lamps (2 kg, value 3) can end up in the 6 kg bag?",
             "Three. best[2] = 3, then best[4] = best[2] + 3 = 6, then best[6] = 9. The same lamp is used again and again."),
    blanks=[(6, "capacity, weight - 1, -1", "Which direction protects the old values?"), (7, "best[c - weight] + value", "What do you gain, and what room is left?"),
            (13, 'float("-inf")', "What is the value of something impossible?")],
    mistake=("""
    items = [("tent", 3, 4), ("stove", 4, 5), ("lamp", 2, 3)]
    capacity = 6
    best = [0] * (capacity + 1)
    print("start", best)
    for name, weight, value in items:
        for c in range(weight, capacity + 1):
            take = best[c - weight] + value
            if take > best[c]:
                best[c] = take
        print(name, best)
    print("best value:", best[capacity])
    """, "It prints 9 instead of 8. The row for the tent already shows 8 at capacity 6, which is two tents.",
             "Loop from the capacity down to the weight, so every read still refers to the row before this item."),
    checks=[
        ("Capacity is 10⁹ and there are 100 items worth at most 100 each. Which state is practical?",
         ["best[c] for every capacity c", "least[v]: the least weight that gives value v"], 1,
         "Total value is at most 10,000, so the second table is small. The first would need 10⁹ entries."),
        ("What does `exact[1]` hold at the end of the program, and why?",
         ["0, because the bag may stay empty", "minus infinity, because no set of items weighs 1 kg"], 1,
         "Only exact weights count there. An empty bag weighs 0, not 1."),
        ("When is best-ratio-first correct?", ["When all items weigh less than the capacity", "When items can be cut into fractions", "Never"], 1,
         "With fractions no capacity is wasted, so each kilogram should go to the best ratio left."),
    ],
    exit="B06-E04", prereqs=["B05-L03"],
    card=("Why does the 0/1 knapsack loop run from high capacity to low?",
          "So that best[c − weight] still describes the items before this one. Going up would let the item be used more than once."),
    glossary={"capacity": "the limit on total weight", "0/1": "each item is used zero times or once"},
)

lesson(
    id="B06-L05", title="Count choices under a modulus", skill="combinatorics-mod", minutes=25,
    objective="Compute how many ways there are to choose k of n items modulo a prime, for many questions, without ever dividing remainders.",
    retrieve=("Why may you reduce modulo p after every addition and multiplication?",
              "The remainder of a sum or product depends only on the remainders of its parts. Division has no such rule."),
    first="""
    Four friends want the two seats of a tandem. Front seat: 4 choices. Back seat: 3 left. That is 12 seatings. If you only care *who* rides, Ana–Ben and Ben–Ana are the same pair. Each pair was counted twice, so there are 12 / 2 = 6 pairs.

    In general, line up everyone and then divide by the orders you do not care about: C(4, 2) = 4! / (2! · 2!) = 24 / 4 = 6.

    Now work modulo 7. We know 12 / 3 = 4. But 12 leaves remainder 5, and 5 / 3 is not a whole number. The trick is to *multiply* by a partner of 3. Since 3 · 5 = 15 leaves 1, the partner is 5. And 5 · 5 = 25 leaves 4, which is right. The partner is called the **modular inverse**.
    """,
    build="""
    **Input:** many pairs n, k. **Output:** C(n, k) modulo the prime p = 1,000,000,007.

    The formula is C(n, k) = n! / (k! · (n − k)!). Store all factorials and all inverse factorials once.

    | i | 0 | 1 | 2 | 3 | 4 |
    |---|---|---|---|---|---|
    | i! mod 7 | 1 | 1 | 2 | 6 | 3 |
    | inverse of i! mod 7 | 1 | 1 | 4 | 6 | 5 |

    C(4, 2) = 3 · 4 · 4 = 48, and 48 mod 7 = 6. Correct.

    The inverse of a is a^(p−2) mod p, because a^(p−1) leaves 1 for a prime p that does not divide a. Compute that power once, for the largest factorial. Then walk down: the inverse of (i−1)! is the inverse of i! times i.

    **Invariant:** `fact[i] · inv[i]` leaves remainder 1 for every i.

    1. Build `fact` from 0 up to the largest n.
    2. Compute the inverse of the last factorial with fast powering.
    3. Build `inv` from the top down.
    4. For each question, return 0 if k < 0 or k > n. Otherwise multiply three table entries.
    """,
    reason="""
    **Correct:** each group of k items appears k! · (n − k)! times among the n! line-ups: every order inside the group and every order outside it. Dividing removes exactly that repetition. Multiplying by the inverse gives the same remainder as the true quotient, because the quotient is a whole number Q with Q · k! · (n − k)! = n!.

    **When it fails:** the modulus must be prime and larger than n. If p divides a factorial, that factorial leaves 0 and has no inverse. For n ≥ p you need Lucas's theorem. For a composite modulus you need other tools.

    **Cost:** O(N + log p) to prepare and O(1) per question. With N = 10⁶ and 10⁵ questions Python needs about a second or less.

    **Alternative:** Pascal's triangle, C(n, k) = C(n−1, k−1) + C(n−1, k), needs no inverse and works for every modulus. It costs O(N²), so it stops at a few thousand.

    **Edge cases:** C(0, 0) = 1. C(3, 5) = 0. In Python, `inv[3 - 5]` would silently read from the end of the list, so test the range first.

    **Languages:** the product of two remainders is below 10¹⁸. It fits `long long` and `u64`, but three factors do not. Reduce after each multiplication.
    """,
    code="""
    MOD = 1_000_000_007
    LIMIT = 40
    fact = [1] * (LIMIT + 1)
    for i in range(1, LIMIT + 1):
        fact[i] = fact[i - 1] * i % MOD
    inv = [1] * (LIMIT + 1)
    inv[LIMIT] = pow(fact[LIMIT], MOD - 2, MOD)
    for i in range(LIMIT, 0, -1):
        inv[i - 1] = inv[i] * i % MOD

    def choose(n, k):
        if k < 0 or k > n:
            return 0
        return fact[n] * inv[k] % MOD * inv[n - k] % MOD

    print("C(4, 2)   =", choose(4, 2))
    print("C(20, 10) =", choose(20, 10))
    print("C(40, 20) =", choose(40, 20), "after the modulus")
    print("C(3, 5)   =", choose(3, 5))
    """,
    lines={
        5: "Reduce at every step. The true 40! has 48 digits. The remainder always fits one machine word.",
        7: "One fast power gives the inverse of the largest factorial. Computing a power for every i would also work, but about 30 times slower.",
        9: "1/(i−1)! = i/i!. Walking down turns one inverse into all of them.",
        12: "Out of range means no way to choose. Without this test Python reads `inv[-2]` and returns a believable wrong number.",
        14: "Multiply by inverses, never divide. Reduce between the factors to stay small in C++ and Rust.",
    },
    predict=("fact[20] was reduced modulo p. Is `fact[20] // (fact[10] * fact[10])` equal to C(20, 10)?",
             "No. 20! is far larger than p, so its remainder no longer has the original factors. Floor division then gives 0 here."),
    blanks=[(7, "MOD - 2", "Which exponent turns a into its inverse, for a prime modulus?"), (9, "inv[i] * i", "1/(i−1)! is 1/i! times what?"),
            (12, "k < 0 or k > n", "When is there no way to choose?")],
    mistake=("""
    MOD = 1_000_000_007
    fact = [1] * 41
    for i in range(1, 41):
        fact[i] = fact[i - 1] * i % MOD

    def choose(n, k):
        if k < 0 or k > n:
            return 0
        return fact[n] // (fact[k] * fact[n - k]) % MOD

    print("C(4, 2)   =", choose(4, 2))
    print("C(20, 10) =", choose(20, 10))
    print("C(40, 20) =", choose(40, 20), "after the modulus")
    print("C(3, 5)   =", choose(3, 5))
    """, "C(4, 2) is right, so small tests pass. C(20, 10) prints 0 instead of 184756, because 20! was already reduced.",
             "Multiply by the modular inverse of the denominator. A remainder can be multiplied, but not divided."),
    checks=[
        ("Modulo 7, what is the inverse of 3?", ["3", "5", "It has none"], 1, "3 · 5 = 15 = 2 · 7 + 1, so the product leaves remainder 1."),
        ("The modulus is 1,000,000,007 and n can be 2·10⁹. What goes wrong with the factorial method?",
         ["Only memory", "n! contains the factor p, so it is 0 modulo p and has no inverse", "Nothing"], 1,
         "Memory is a problem too, but even with enough memory the values would be 0."),
        ("You choose a chair and a secretary from 5 people. How many ways?", ["C(5, 2) = 10", "5 · 4 = 20"], 1,
         "The two roles are different, so order matters. Do not divide by 2!."),
    ],
    exit="B06-E05", prereqs=["B03-L04"],
    card=("How do you compute n! / (k! (n−k)!) modulo a prime p?",
          "Multiply n! by the inverses of k! and (n−k)!. An inverse is a^(p−2) mod p. This needs n < p."),
    glossary={"modular inverse": "the number that multiplies with a to leave remainder 1", "factorial": "n! = 1 · 2 · … · n, the number of orders of n items"},
)

lesson(
    id="B06-L06", title="Prove a greedy choice by swapping", skill="exchange-argument", minutes=25,
    objective="Choose the most non-overlapping intervals greedily, prove the choice with a swap, and recognise when payments make the same greedy rule fail.",
    retrieve=("What does it take to show that a greedy rule is wrong?",
              "One input where the rule gives a worse result than some other legal choice. One counterexample is enough."),
    first="""
    One room, four bookings: 1–3, 2–5, 4–6 and 6–8 o'clock. You want to accept as many as possible. Take the one that *ends first*: 1–3. The room is free again at 3. Next ending first: 4–6. Then 6–8. Three bookings.

    Why is ending first safe? Suppose a friend has a better plan that starts with 2–5. Swap that booking for 1–3. The room is free earlier, so everything later in the plan still fits. The friend's plan did not get worse. This swap is called an **exchange argument**.

    The picture stops working when bookings pay different amounts. If 2–5 pays 90 and 1–3 pays 10, the swap loses 80. The count survived the swap. The money does not.
    """,
    build="""
    **Input:** intervals [start, end), each with a payment. A booking may start exactly when another ends.

    **Question A: how many fit?** Sort by end. Take an interval if it starts no earlier than the last taken end.

    **Question B: how much money?** Sort by end. For each interval decide take or skip:

    | Interval | Pay | Ends ≤ its start | Take | Skip | Best so far |
    |---|---|---|---|---|---|
    | 1–3 | 10 | none | 0 + 10 | 0 | 10 |
    | 2–5 | 90 | none | 0 + 90 | 10 | 90 |
    | 4–6 | 10 | 1–3 | 10 + 10 | 90 | 90 |
    | 6–8 | 20 | first three | 90 + 20 | 90 | 110 |

    **Invariant for A:** after each step, no plan with the same number of bookings leaves the room free earlier.
    **Invariant for B:** `best[i]` is the most money from the first i intervals in end order.

    1. Sort by end.
    2. For A, keep `free_from`. For each interval with start ≥ `free_from`, take it and set `free_from` to its end.
    3. For B, use binary search to find k, the number of earlier intervals that end by this start.
    4. Set `best[i + 1] = max(best[i], best[k] + pay)`.
    """,
    reason="""
    **A is correct:** let g be the first interval our rule takes and let P be any best plan. The first booking in P ends no earlier than g. Replace it with g. Nothing overlaps, and the count is the same. So some best plan starts with g. Apply the same argument to the bookings that start after g ends.

    **Why other orders fail:** shortest first picks 4–6 from the bookings 1–5, 4–6 and 5–9 and ends with 1 instead of 2. Earliest start picks 0–10 and blocks 1–2 and 3–4.

    **Why A does not solve B:** in the example A keeps 1–3, 4–6 and 6–8 and earns 40. The best plan is 2–5 and 6–8 with 110. A swap argument needs the exchanged items to be worth the same.

    **Terminates:** both are one pass over a sorted list.

    **Cost:** O(n log n) time for both, from sorting and the searches. For n = 2·10⁵ that is a few million steps.

    **How to use the method:** compare your first choice with an arbitrary best plan. Swap it in. Ask two questions: is the plan still legal, and is it no worse? If either answer can be no, look for a counterexample or use DP.

    **Languages:** Python's sort is stable and Rust's `sort` is too. C++ `std::sort` is not. The rule here must not depend on how ties are ordered, and it does not.
    """,
    code="""
    from bisect import bisect_right

    def most_bookings(jobs):
        free_from, taken = 0, []
        for end, start, pay in sorted(jobs):
            if start >= free_from:
                taken.append((start, end, pay))
                free_from = end
        return taken

    def most_money(jobs):
        jobs = sorted(jobs)
        ends = [job[0] for job in jobs]
        best = [0]
        for i, (end, start, pay) in enumerate(jobs):
            k = bisect_right(ends, start, 0, i)
            best.append(max(best[i], best[k] + pay))
        return best[-1]

    jobs = [(3, 1, 10), (5, 2, 90), (6, 4, 10), (8, 6, 20)]
    taken = most_bookings(jobs)
    print("most bookings:", len(taken), "->", [(s, e) for s, e, _ in taken])
    print("money from that plan:", sum(pay for _, _, pay in taken))
    print("most money:", most_money(jobs))
    """,
    lines={
        5: "The end time comes first in each tuple, so this sorts by end. Sorting by start or by length can lose bookings.",
        6: "`>=` because a booking may begin the moment the last one ends. With `>` the booking 6–8 would be refused.",
        8: "Only the last end matters. Everything taken before it is finished.",
        16: "Count the earlier intervals that end by this start. They are a prefix of the sorted list, so `best[k]` covers exactly them.",
        17: "Skip keeps `best[i]`. Take adds the payment to the best plan that is finished in time.",
    },
    predict=("The booking 2–5 pays 90. Does the earliest-end rule take it?",
             "No. It takes 1–3 first, and 2–5 starts before 3. The rule never looks at the payment."),
    blanks=[(6, "start >= free_from", "When does this booking fit?"), (8, "end", "When is the room free again?"),
            (17, "best[k] + pay", "What does taking this booking earn in total?")],
    mistake=("""
    def most_money(jobs):
        free_from, money = 0, 0
        for end, start, pay in sorted(jobs):
            if start >= free_from:
                money += pay
                free_from = end
        return money

    jobs = [(3, 1, 10), (5, 2, 90), (6, 4, 10), (8, 6, 20)]
    print("most money:", most_money(jobs))
    """, "It prints 40. The plan has the most bookings, but it gave up the one that pays 90. The best is 110.",
             "The swap argument fails when items have different values. Compare take and skip for each interval with DP instead."),
    checks=[
        ("Bookings 1–5, 4–6, 5–9. Which rule finds the largest number?", ["Shortest first", "Earliest end first"], 1,
         "Shortest first takes 4–6, which blocks both others. Earliest end takes 1–5 and then 5–9."),
        ("In the swap, which fact keeps the plan legal?",
         ["The new booking pays more", "The new booking ends no later than the one it replaces", "The new booking is shorter"], 1,
         "Ending no later means every following booking still starts in time."),
        ("All payments are equal. What is true?", ["The two questions have the same best plans", "Only DP is correct"], 0,
         "Money is then the count times a constant, so the greedy rule solves both."),
    ],
    exit="B06-E06", transfer="B06-E20", prereqs=["B03-L03", "B04-L04"],
    card=("What are the two things to check when you swap a greedy choice into an optimal plan?",
          "The plan is still legal, and it is no worse. For weighted intervals the second check fails, so use DP."),
    glossary={"exchange argument": "a proof that swaps one choice into an optimal plan without making it worse",
              "half-open interval": "includes its start but not its end, written [start, end)"},
)

lesson(
    id="B06-L07", title="The longest path in a tree", skill="tree-traversal", minutes=22,
    objective="Walk a tree without recursion, record distance and parent, and find its longest path with two sweeps, with a reason why two are enough.",
    retrieve=("How many different simple paths connect two given nodes of a tree?",
              "Exactly one. A second one would close a cycle."),
    first="""
    Take beads joined by strings of different lengths, with no loops. Pick up any bead and let the rest hang. The lowest bead is the farthest one from your hand. Now hold *that* bead instead and let the rest hang again. The distance from your hand to the new lowest bead is the longest distance in the whole structure.

    With beads 1–2 (3 cm), 2–3 (4), 2–4 (2), 4–5 (6), 1–6 (2): hold bead 1 and the lowest is 5, at 11 cm. Hold bead 5 and the lowest is 6, at 13 cm. The longest path is 13.

    This path is called the **diameter**. The picture stops at negative lengths. Strings cannot have them, and with negative edges the two-step method can fail.
    """,
    build="""
    **Input:** n nodes and n − 1 roads with lengths ≥ 0. **Output:** the two ends and the length of a longest path.

    A **sweep** from s visits every node once and stores its distance and parent. In a tree any visiting order gives the right distance, because there is only one path.

    | Sweep | 1 | 2 | 3 | 4 | 5 | 6 | farthest |
    |---|---|---|---|---|---|---|---|
    | from 1 | 0 | 3 | 7 | 5 | 11 | 2 | 5 |
    | from 5 | 11 | 8 | 12 | 6 | 0 | 13 | 6 |

    **Invariant of a sweep:** a node on the stack already has its final distance.

    1. Sweep from any node. Let A be a farthest node.
    2. Sweep from A. Let B be a farthest node.
    3. The path A–B is a longest path. Follow the parents from B back to A to list it.

    Useful extra fact: for *every* node v, the farthest node from v is A or B (or ties with one of them). So a third sweep, from B, gives each node's worst distance as max(distance to A, distance to B).
    """,
    reason="""
    **Why the first sweep ends at a diameter end:** let X–Y be a longest path and let s be the start. Let t be the node of X–Y closest to s. Then A is at least as far from t as X and Y are, otherwise X or Y would have been farther from s. The path from t to A can share roads with only one half of X–Y, say the X half. So A to t to Y is a path, and it is at least as long as X–Y. That makes A an end of some longest path. This step uses lengths ≥ 0.

    **Terminates:** each node is pushed once, when its distance is first set.

    **Cost:** O(n) time and memory per sweep. For n = 2·10⁵ two sweeps take well under a second.

    **Counterexample for one sweep:** from node 1 above, the largest distance is 11. That is the depth of the tree from node 1, not its diameter.

    **Alternative:** for each node, combine its two deepest child branches. This also takes O(n) and still works with negative lengths, but it needs a bottom-up order.

    **Languages:** a recursive walk on a path of 2·10⁵ nodes exceeds Python's default limit of 1000 calls, and it can overflow the 8 MB main-thread stack in C++ or Rust. An explicit stack avoids this in all three.
    """,
    code="""
    def sweep(adj, start):
        dist = {start: 0}
        parent = {start: None}
        stack = [start]
        while stack:
            v = stack.pop()
            for w, length in adj[v]:
                if w not in dist:
                    dist[w] = dist[v] + length
                    parent[w] = v
                    stack.append(w)
        far = max(dist, key=dist.get)
        return far, dist[far], parent

    roads = [(1, 2, 3), (2, 3, 4), (2, 4, 2), (4, 5, 6), (1, 6, 2)]
    adj = {v: [] for v in range(1, 7)}
    for a, b, length in roads:
        adj[a].append((b, length))
        adj[b].append((a, length))
    a, depth, _ = sweep(adj, 1)
    b, length, parent = sweep(adj, a)
    path = [b]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    print("farthest from 1:", a, "at", depth)
    print("longest path:", path, "length", length)
    """,
    lines={
        4: "An explicit stack instead of recursion. A long thin tree would otherwise exceed the call limit.",
        8: "Do not walk back to the parent. Without this test the walk bounces between two nodes forever.",
        12: "The node with the largest distance. Ties do not matter: every farthest node is an end of some longest path.",
        19: "Roads work both ways. Store only one direction and some sweeps cannot reach every node.",
        21: "The second sweep starts from the node the first one found. Starting from node 1 again would repeat the same answer.",
        23: "Walk the parents back to the start of the second sweep. That lists the path itself.",
    },
    predict=("From node 1 the farthest node is 5, at distance 11. Is the longest path 11?",
             "No. 11 is the longest path that *starts at node 1*. From node 5 the farthest node is 6, at 13."),
    blanks=[(8, "w not in dist", "Which neighbours are new?"), (9, "dist[v] + length", "How far is the neighbour from the start?"),
            (21, "sweep(adj, a)", "Where must the second sweep begin?")],
    mistake=("""
    def sweep(adj, start):
        dist = {start: 0}
        stack = [start]
        while stack:
            v = stack.pop()
            for w, length in adj[v]:
                if w not in dist:
                    dist[w] = dist[v] + length
                    stack.append(w)
        far = max(dist, key=dist.get)
        return far, dist[far]

    roads = [(1, 2, 3), (2, 3, 4), (2, 4, 2), (4, 5, 6), (1, 6, 2)]
    adj = {v: [] for v in range(1, 7)}
    for a, b, length in roads:
        adj[a].append((b, length))
        adj[b].append((a, length))
    far, depth = sweep(adj, 1)
    print("longest path: from 1 to", far, "length", depth)
    """, "It prints 11. That is right only when the start happens to be an end of a longest path.",
             "Sweep again from the farthest node. The second result is the diameter."),
    checks=[
        ("You start the first sweep at a node in the middle of the tree. Is the final answer still right?",
         ["Yes, any start works", "No, you must start at a leaf"], 0,
         "The argument never uses anything about the start."),
        ("What is the greatest distance from node v to any node, once you know diameter ends A and B?",
         ["half of the diameter", "max(dist(v, A), dist(v, B))", "dist(v, A) + dist(v, B)"], 1,
         "Some end of the diameter is always a farthest node."),
        ("The graph has one extra road, so it contains a cycle. What breaks first?",
         ["Nothing", "The stack walk no longer gives shortest distances, and the swap argument fails"], 1,
         "With two routes between nodes, the first one found need not be the shortest."),
    ],
    exit="B06-E07", transfer="B06-E21", prereqs=["B05-L02"],
    card=("How do you find a longest path in a tree with nonnegative lengths?",
          "Sweep from any node to find a farthest node A. Sweep from A to find B. The path A–B is a longest path."),
    glossary={"diameter": "a longest path in a tree, or its length", "sweep": "one traversal that records the distance from a start to every node"},
)

lesson(
    id="B06-L08", title="Compute answers in dependency order", skill="topological-dp", minutes=25,
    objective="Process a directed graph so that every value is final before it is used, detect cycles on the way, and run a DP in that order.",
    retrieve=("In a DP over positions, why do we fill the table from left to right?",
              "Each entry uses only earlier entries, so they are already final when we read them."),
    first="""
    To bake a cake you mix after weighing, and you bake after mixing and after heating the oven. Each step has a **waiting count**: the number of steps that must finish first. Weighing 0, heating 0, mixing 1, baking 2.

    Start any step whose count is 0. When it finishes, lower the count of each step that waited for it. Mixing drops to 0 and becomes ready. Baking drops to 1, then to 0.

    The order you get is a **topological order**. The picture stops when two steps wait for each other. In a kitchen somebody would notice. A program sees only that nothing is ready while steps remain. That is how it detects a cycle.
    """,
    build="""
    **Input:** arrows a → b, meaning a comes before b. **Output here:** the number of different routes from a start to a goal.

    `ways[v]` is the number of routes from the start to v. Every arrow v → w adds `ways[v]` to `ways[w]`. This is right only if `ways[v]` is final at that moment.

    Arrows: 0→3, 0→2, 3→2, 2→1, 3→1. Waiting counts: node 1 has 2, node 2 has 2, node 3 has 1.

    | Processed | ways[0] | ways[3] | ways[2] | ways[1] | Newly ready |
    |---|---|---|---|---|---|
    | 0 | 1 | 1 | 1 | 0 | 3 |
    | 3 | 1 | 1 | 2 | 1 | 2 |
    | 2 | 1 | 1 | 2 | 3 | 1 |
    | 1 | 1 | 1 | 2 | 3 | none |

    **Invariant:** when a node leaves the queue, all its predecessors have been processed, so its value is final.

    1. Count the incoming arrows of every node.
    2. Queue every node with count 0.
    3. Take a node. Push its value along each outgoing arrow and lower that target's count. Queue the target when its count reaches 0.
    4. If fewer than n nodes were processed, there is a cycle.
    """,
    reason="""
    **Correct:** a node enters the queue only when its last predecessor has been processed. Every route to w ends with exactly one arrow v → w, so the routes split into groups by that last arrow. Adding `ways[v]` over all predecessors counts each route once.

    **Terminates and detects cycles:** each node enters the queue at most once. Nodes on a cycle wait for each other and never reach 0. If there is no cycle, following arrows backwards from any unprocessed node must end at an unprocessed node with count 0, which is a contradiction.

    **Cost:** O(n + m). For 2·10⁵ nodes and arrows that is well under a second.

    **Counterexample for numeric order:** in the example, going 0, 1, 2, 3 sends the value of node 2 to node 1 before node 3 has reached node 2. The result is 2 instead of 3.

    **Variants:** replace "add" by "max plus duration" for the longest chain, or by "or" for reachability. The order stays the same.

    **Alternative:** recursion with memory (`solve(v)` asks its predecessors) finds the same order by itself. It can exceed the recursion limit on long chains, and it needs extra marks to notice a cycle.

    **Languages:** route counts can grow like 2ⁿ. Python integers grow with them. In C++ and Rust they overflow, which is why such tasks ask for a remainder.
    """,
    code="""
    from collections import deque

    def count_routes(n, arrows, start, goal):
        out = [[] for _ in range(n)]
        waiting = [0] * n
        for a, b in arrows:
            out[a].append(b)
            waiting[b] += 1
        ways = [0] * n
        ways[start] = 1
        ready = deque(v for v in range(n) if waiting[v] == 0)
        order = []
        while ready:
            v = ready.popleft()
            order.append(v)
            for w in out[v]:
                ways[w] += ways[v]
                waiting[w] -= 1
                if waiting[w] == 0:
                    ready.append(w)
        if len(order) < n:
            return f"cycle: only {len(order)} of {n} nodes could be ordered"
        return f"{ways[goal]} routes, order {order}"

    arrows = [(0, 3), (0, 2), (3, 2), (2, 1), (3, 1)]
    print(count_routes(4, arrows, 0, 1))
    print(count_routes(3, [(0, 1), (1, 2), (2, 1)], 0, 2))
    """,
    lines={
        8: "Count arrows that come *in*. Counting outgoing arrows gives the reverse order.",
        11: "Every node with nothing to wait for, not only the start. Leave one out and its targets never become ready.",
        17: "Safe because v is final now. In any other order this line may send an unfinished number.",
        18: "One arrow is done. Repeated arrows are counted once each on line 8 and once each here, so they balance.",
        19: "Queue a node only after its last predecessor. Queuing it on the first visit is BFS, and gives wrong counts.",
        21: "Nodes on a cycle never reach 0. The missing nodes are the only sign.",
    },
    predict=("If we processed the nodes as 0, 1, 2, 3 instead, how many routes to node 1 would we count?",
             "2. Node 2 passes on its value 1 before node 3 has added to it, so the route 0–3–2–1 is lost."),
    blanks=[(8, "waiting[b] += 1", "Whose count grows for an arrow a → b?"), (17, "ways[v]", "What does this arrow pass on?"),
            (19, "waiting[w] == 0", "When is a node ready?")],
    mistake=("""
    def count_routes(n, arrows, start, goal):
        out = [[] for _ in range(n)]
        for a, b in arrows:
            out[a].append(b)
        ways = [0] * n
        ways[start] = 1
        for v in range(n):
            for w in out[v]:
                ways[w] += ways[v]
        return f"{ways[goal]} routes, order {list(range(n))}"

    arrows = [(0, 3), (0, 2), (3, 2), (2, 1), (3, 1)]
    print(count_routes(4, arrows, 0, 1))
    """, "It prints 2 routes instead of 3. Node 2 was used before node 3 had added its route to it.",
             "Process nodes in topological order. Numbers are only names and say nothing about dependencies."),
    checks=[
        ("Two nodes are ready at the same time. Does the choice change the DP result?",
         ["Yes, take the smaller number", "No, both are already final"], 1,
         "A ready node has no unprocessed predecessor, so neither depends on the other."),
        ("After the loop, 7 of 10 nodes were processed. Which statement is certain?",
         ["The other 3 nodes are all on one cycle", "The graph contains a cycle", "The graph is not connected"], 1,
         "Some of the 3 may only depend on a cycle without being part of it."),
        ("You want the *longest* route by number of arrows. What changes?",
         ["The order", "The update: best[w] = max(best[w], best[v] + 1)"], 1,
         "The order only guarantees final values. The update decides what is computed."),
    ],
    exit="B06-E08", prereqs=["B05-L03", "B05-L01"],
    card=("How do you run a DP on a directed graph, and how do you notice a cycle?",
          "Process nodes whose incoming count has dropped to 0. If fewer than n nodes are processed, there is a cycle."),
    glossary={"topological order": "an order in which every arrow points forwards", "DAG": "a directed graph without cycles"},
)

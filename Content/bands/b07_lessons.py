from authoring import lesson

lesson(
    id="B07-L01", title="Weak links and closed circles in a graph", skill="scc-bridges", minutes=35,
    objective="Find the roads whose loss splits a network and the groups of nodes that can all reach each other, each in linear time with one depth-first idea.",
    retrieve=("A DFS explores a connected undirected graph. Where can an edge lead that is not part of the DFS tree?",
              "Only from a node to one of its ancestors or descendants. It never jumps sideways between finished branches."),
    first="""
    Six towns. Roads 0–1, 1–2 and 2–0 form a triangle. Roads 3–4, 4–5 and 5–3 form another. Road 2–3 joins them. Close 0–1 and everybody can still travel, using the other two sides. Close 2–3 and the map falls apart. Road 2–3 is a **bridge**: no cycle contains it.

    Now make the roads one-way: 0→1→2→0, then 2→3, then 3→4→5→3, then 5→6. From 0 you can reach 3, but you can never come back. Towns 0, 1 and 2 can all reach each other, so they form one **strongly connected component**. So do 3, 4 and 5. Town 6 is a component alone.

    If you draw each component as one dot, the remaining arrows never form a cycle. That small picture is what makes components useful.
    """,
    build="""
    **Bridges.** Walk the graph depth first. `tin[v]` is the visiting time. `low[v]` is the smallest visiting time that the subtree of v can touch with one extra road. The road above v is a bridge when `low[v] = tin[v]`.

    Visiting order for the two triangles: 0, 2, 3, 5, 4, 1.

    | v | reached by road | tin | low | bridge above v? |
    |---|---|---|---|---|
    | 1 | 1–2 | 5 | 0, by road 0–1 | no |
    | 4 | 4–5 | 4 | 2, by road 3–4 | no |
    | 5 | 5–3 | 3 | 2, from child 4 | no |
    | 3 | 2–3 | 2 | 2 | **yes** |
    | 2 | 2–0 | 1 | 0, from child 1 | no |

    **Strong components.** Two walks are enough.

    1. Walk along the arrows. Note each node when it is *finished*, after everything below it.
    2. Go through the nodes from the last finished to the first. From each node without a group, walk *against* the arrows. Everything newly reached joins its group.

    **Invariant for step 2:** when a walk starts at a root, every unassigned node that can reach the root can also be reached from it.
    """,
    reason="""
    **Bridge test:** the subtree of v hangs on one road. If another road leads from the subtree to an earlier node, closing the road above v disconnects nothing. That is exactly `low[v] < tin[v]`. If there is no such road, the subtree is cut off.

    **Component test:** if component X has an arrow to component Y, the last finished node of X comes after all of Y. So the backward walk starts in a component that no unassigned component points to. It cannot leave that component.

    **Parallel roads:** two roads between the same towns protect each other. Skip the *road* you came by, not the town. Skipping the town reports a false bridge.

    **Cost:** each walk touches every node and edge a constant number of times, so O(n + m).

    **Naive alternative:** remove each road and test connectivity. That costs O(m · (n + m)), about 8·10¹⁰ steps for 2·10⁵ roads.

    **Tarjan's one-pass method** finds strong components with `low` values and a stack. It is faster by a constant, but the condition "still on the stack" is easy to forget.

    **Languages:** recursion on a path of 2·10⁵ nodes exceeds Python's default limit and can overflow the stack in C++ and Rust. The code below uses its own stack. In Rust, indices into vectors avoid fights with the borrow checker.
    """,
    code="""
    def bridges(n, roads):
        adj = [[] for _ in range(n)]
        for i, (a, b) in enumerate(roads):
            adj[a].append((b, i))
            adj[b].append((a, i))
        tin, via, order = [-1] * n, [-1] * n, []
        for root in range(n):
            stack = [(root, -1)]
            while stack:
                v, road = stack.pop()
                if tin[v] == -1:
                    tin[v], via[v] = len(order), road
                    order.append(v)
                    stack += [(w, i) for w, i in adj[v] if tin[w] == -1]
        low = tin[:]
        for v in reversed(order):
            for w, i in adj[v]:
                if i != via[v]:
                    low[v] = min(low[v], low[w] if via[w] == i else tin[w])
        return [roads[via[v]] for v in order if via[v] >= 0 and low[v] == tin[v]]
    def strong_groups(n, arrows):
        out, back = [[] for _ in range(n)], [[] for _ in range(n)]
        for a, b in arrows:
            out[a].append(b)
            back[b].append(a)
        group, finished = [None] * n, []
        for root in range(n):
            stack = [(root, False)]
            while stack:
                v, leaving = stack.pop()
                if leaving:
                    finished.append(v)
                elif group[v] is None:
                    group[v] = -1
                    stack += [(v, True)] + [(w, False) for w in out[v]]
        for root in reversed(finished):
            stack = [root]
            while stack:
                v = stack.pop()
                if group[v] == -1:
                    group[v] = root
                    stack += back[v]
        return group
    print("bridges:", bridges(6, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3)]))
    print("groups: ", strong_groups(7, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3), (5, 6)]))
    """,
    lines={
        11: "A node counts as visited when it is *popped*. Its parent is then the most recent node that pushed it, which gives a true depth-first tree.",
        16: "Children come later in `order`, so the reversed order handles every child before its parent.",
        18: "Ignore only the road used to enter v. A second road to the same parent must count.",
        19: "For a tree road take everything the child can touch. For any other road take the visiting time of its far end.",
        20: "`low[v] == tin[v]` means nothing in the subtree of v touches an earlier node.",
        35: "The entry (v, True) lies below v's neighbours on the stack. It comes up only when all of them are finished.",
        36: "Start with the node that finished last. In the first-finished order the walk would leak into other components.",
        42: "Walk against the arrows. Walking forwards would reach other components as well.",
    },
    predict=("Add a second road between 2 and 3. Which bridges remain?",
             "None. The two parallel roads form a cycle of length two, so closing one of them leaves the other."),
    blanks=[(18, "i != via[v]", "Which single road must be ignored?"), (19, "low[w] if via[w] == i else tin[w]", "Tree road or other road: what does each offer?"),
            (36, "reversed(finished)", "In which order do the backward walks start?")],
    mistake=("""
    def bridges(n, roads):
        adj = [[] for _ in range(n)]
        for i, (a, b) in enumerate(roads):
            adj[a].append((b, i))
            adj[b].append((a, i))
        tin, via, order = [-1] * n, [-1] * n, []
        stack = [(0, -1)]
        while stack:
            v, road = stack.pop()
            if tin[v] == -1:
                tin[v], via[v] = len(order), road
                order.append(v)
                stack += [(w, i) for w, i in adj[v] if tin[w] == -1]
        low = tin[:]
        for v in reversed(order):
            for w, i in adj[v]:
                if i != via[v]:
                    low[v] = min(low[v], tin[w])
        return [roads[via[v]] for v in order if via[v] >= 0 and low[v] == tin[v]]

    print("bridges:", bridges(6, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3)]))
    """, "It also reports 2–0 and 5–3. Node 2 has no road of its own to an earlier town, but its child 1 has one, and that knowledge is lost.",
             "Pass `low` upwards: for a tree road use the child's `low`, not its visiting time."),
    checks=[
        ("Every component of a directed graph is drawn as one dot. What can you say about the arrows between dots?",
         ["They may form cycles", "They never form a cycle", "There is at most one"], 1,
         "A cycle through two dots would let all their nodes reach each other, so they would be one component."),
        ("A connected graph has n nodes and n − 1 roads. How many bridges does it have?", ["none", "n − 1", "it depends"], 1,
         "It is a tree. No road lies on a cycle, so each one is a bridge."),
        ("Why does the first walk record finishing times and not visiting times?",
         ["They are smaller", "The last finished node lies in a component that no other unassigned component points to", "It saves memory"], 1,
         "With visiting order, a start in the middle of the graph would come first even though others point to it."),
    ],
    exit="B07-E01", prereqs=["B05-L02", "B06-L08"],
    card=("What does low[v] store, and when is the road above v a bridge?",
          "The earliest visiting time that v's subtree can touch without the road above v. It is a bridge when low[v] = tin[v]."),
    glossary={"bridge": "an edge that lies on no cycle, so removing it disconnects something",
              "strongly connected component": "a largest group of nodes that can all reach each other along the arrows"},
)

lesson(
    id="B07-L02", title="Let every subtree report to its parent", skill="tree-dp", minutes=28,
    objective="Choose the few facts a parent needs from each child, compute them bottom-up, and combine them into one answer for the whole tree.",
    retrieve=("What must a DP state contain?",
              "Everything about the past that can influence later decisions, and nothing else."),
    first="""
    Five shops in a tree: 1–2, 2–3, 3–4, 3–5. Their profits are 6, 1, 2, 4 and 5. You may open any shops, but never two that are directly joined. What is the most profit?

    Look at shop 3 with its children 4 and 5. If 3 is open, both children are closed: 2. If 3 is closed, open both: 4 + 5 = 9. These two numbers are all that shop 2 will ever ask about. It does not matter to shop 2 *which* shops below are open.

    So each shop sends two numbers up: the best profit of its subtree when it is open, and when it is closed. The answer is the larger number at the root. Here it is 15, from the shops 1, 4 and 5. Shops 2 and 3 are both closed, side by side, and that is allowed.
    """,
    build="""
    **State:** `take[v]` is the best total in the subtree of v if v is chosen. `skip[v]` is the best if it is not.

    - `take[v] = value[v] + Σ skip[child]`
    - `skip[v] = Σ max(take[child], skip[child])`

    | v | value | children | take | skip |
    |---|---|---|---|---|
    | 4 | 4 | none | 4 | 0 |
    | 5 | 5 | none | 5 | 0 |
    | 3 | 2 | 4, 5 | 2 + 0 + 0 = 2 | 4 + 5 = 9 |
    | 2 | 1 | 3 | 1 + 9 = 10 | max(2, 9) = 9 |
    | 1 | 6 | 2 | 6 + 9 = 15 | max(10, 9) = 10 |

    **Invariant:** when v is handled, both numbers of each child are final.

    1. Pick a root. List the nodes so that parents come before children.
    2. Go through the list backwards. Combine the children into the two numbers.
    3. Print the larger number of the root.

    **How to find the states for a new problem:** imagine the road between v and its parent. Ask what the parent must know about the lower side to decide correctly. Two situations with the same answer can share a state.
    """,
    reason="""
    **Correct:** below v, the subtrees of different children share no road. Once the state of v is fixed, each child can be solved on its own, and the best parts add up. If v is taken, all children must be skipped. If not, each child is free to choose.

    **Terminates:** every node is handled once.

    **Cost:** O(n), because each road is used once from child to parent. If a state also holds a size up to k, combining children costs more. Merging sizes only up to the real subtree sizes gives O(n²) in total, or O(n·k) with a cap.

    **Counterexample for a shortcut:** "take the better of the even and the odd levels" gives 6 + 2 = 8 or 1 + 4 + 5 = 10 here, but the best is 15. An optimal choice can leave two neighbours closed.

    **Alternative:** a greedy rule from the leaves up works for *equal* values: always take a leaf. With different values you need both numbers.

    **When it stops working:** on a graph with cycles, two branches can meet again, and they are no longer independent.

    **Languages:** the backwards list replaces recursion, which matters for long paths. In C++ and Rust, sums of 2·10⁵ values up to 10⁹ need 64 bits.
    """,
    code="""
    def best_choice(value, roads):
        n = len(value)
        adj = [[] for _ in range(n)]
        for a, b in roads:
            adj[a - 1].append(b - 1)
            adj[b - 1].append(a - 1)
        parent = [-1] * n
        order = [0]
        for v in order:
            for w in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    order.append(w)
        take, skip = value[:], [0] * n
        for v in reversed(order):
            print(f"shop {v + 1}: take {take[v]}, skip {skip[v]}")
            if parent[v] >= 0:
                take[parent[v]] += skip[v]
                skip[parent[v]] += max(take[v], skip[v])
        return max(take[0], skip[0])

    value = [6, 1, 2, 4, 5]
    print("best:", best_choice(value, [(1, 2), (2, 3), (3, 4), (3, 5)]))
    """,
    lines={
        9: "The list grows while it is read. Parents are always added before their children.",
        11: "In a tree the parent is the only neighbour already seen. Without this test the walk goes up and down forever.",
        14: "A node without children already has its final values: its own value, and 0.",
        15: "Backwards, so each node has received the reports of all its children.",
        18: "A chosen parent forbids the child, so only the child's `skip` may be added.",
        19: "A closed parent allows both. Using only `take[v]` would force neighbours to alternate.",
    },
    predict=("Shop 3 has take 2 and skip 9. Shop 2 has value 1. What are take and skip for shop 2?",
             "take = 1 + 9 = 10. skip = max(2, 9) = 9. Shop 2 may be closed even though shop 3 is closed too."),
    blanks=[(15, "reversed(order)", "Who must report first?"), (18, "skip[v]", "What is allowed below a chosen parent?"),
            (19, "max(take[v], skip[v])", "What is allowed below a closed parent?")],
    mistake=("""
    def best_choice(value, roads):
        n = len(value)
        adj = [[] for _ in range(n)]
        for a, b in roads:
            adj[a - 1].append(b - 1)
            adj[b - 1].append(a - 1)
        parent = [-1] * n
        order = [0]
        for v in order:
            for w in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    order.append(w)
        take, skip = value[:], [0] * n
        for v in reversed(order):
            print(f"shop {v + 1}: take {take[v]}, skip {skip[v]}")
            if parent[v] >= 0:
                take[parent[v]] += skip[v]
                skip[parent[v]] += take[v]
        return max(take[0], skip[0])

    value = [6, 1, 2, 4, 5]
    print("best:", best_choice(value, [(1, 2), (2, 3), (3, 4), (3, 5)]))
    """, "It prints 10 instead of 15. Shop 2 reports skip 2, because the program insists that shop 3 is open whenever shop 2 is closed.",
             "The rule forbids two open neighbours. It does not forbid two closed ones. Use `max(take[v], skip[v])`."),
    checks=[
        ("Every road must have at least one *open* end. Which line changes?",
         ["take: a chosen parent now needs open children", "skip: a closed parent now needs all children open", "Neither"], 1,
         "A road with a closed upper end needs an open lower end, so skip[v] = Σ take[child]. You would also minimise instead of maximise."),
        ("Why may the results of two children be added?",
         ["They have the same size", "No road joins their subtrees, so their choices do not affect each other", "The tree is balanced"], 1,
         "Independence is the whole reason tree DP works."),
        ("You choose a different root. What changes?", ["The final answer", "The numbers per node, but not the final answer"], 1,
         "The rule about neighbours does not mention a root. The root only fixes the order of work."),
    ],
    exit="B07-E02", prereqs=["B06-L07", "B05-L03"],
    card=("How do you find the states of a tree DP?",
          "Look at one node and its parent. A state is exactly what the parent must know about the subtree to decide correctly."),
    glossary={"subtree": "a node together with everything below it, once a root is fixed", "independent set": "a choice of nodes with no two joined directly"},
)

lesson(
    id="B07-L03", title="Jump by powers of two", skill="lca-lifting", minutes=30,
    objective="Precompute jumps of length 1, 2, 4, 8, … and use them to climb a tree, find where two paths meet, and answer range minimum on a fixed array.",
    retrieve=("How do you write 13 as a sum of different powers of two?",
              "8 + 4 + 1. In binary it is 1101. Any number up to n needs at most about log₂ n parts."),
    first="""
    A tree with eight nodes, given by parents: nodes 1 and 2 hang under 0, nodes 3 and 4 under 1, node 5 under 3, node 6 under 5, node 7 under 2.

    From node 6, the parent is 5, two steps up is 3, four steps up is 0. If each node stores its jumps of 1, 2 and 4 steps, then going up 3 steps takes two jumps: 1 and then 2. That is 6 → 5 → 1.

    Where do the ways up from 6 and from 4 meet? Node 6 is at depth 4 and node 4 at depth 2. Lift 6 by two steps to node 3. Now 3 and 4 are at the same depth, and both have parent 1. So they meet at 1, the **lowest common ancestor**, or LCA.

    With a million nodes a walk one step at a time can take a million steps. With jumps it takes about 20.
    """,
    build="""
    `up[j][v]` is the node 2ʲ steps above v. The root's parent is the root itself.

    | v | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
    |---|---|---|---|---|---|---|---|---|
    | 1 step | 0 | 0 | 0 | 1 | 1 | 3 | 5 | 2 |
    | 2 steps | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 0 |
    | 4 steps | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

    Each row comes from the one above: 2 steps are 1 step, then 1 step again.

    **Meeting point of a and b:**

    1. Lift the deeper one until the depths are equal.
    2. If they are now the same node, that is the answer.
    3. Try jumps from the longest to the shortest. Jump with both only if they land on *different* nodes.
    4. Both now stand directly below the meeting point. Return the parent.

    **Invariant in step 3:** a and b have equal depth and have not met.

    **The same doubling on an array:** `rows[j][i]` is the minimum of the 2ʲ values from position i on. A range of length 6 is covered by two blocks of length 4 that overlap. This is a **sparse table**.
    """,
    reason="""
    **Step 3 is correct:** "the ancestors 2ʲ steps up are equal" stays true for all longer jumps once it is true. So the largest jump that keeps them apart can be put together from the longest powers down. If the landing nodes are equal, the meeting point may be lower, so do not jump.

    **Overlap:** counting some values twice does not matter for a minimum, because min(x, x) = x. The same holds for maximum and gcd. It fails for sums, counts and products.

    **Cost:** O(n log n) time and memory to build. A tree question takes O(log n). A range-minimum question takes O(1).

    **Limits:** both tables are fixed. If a parent or an array value changes, O(n) entries can become wrong. For changing arrays use a segment tree.

    **Distances:** with depths by length, dist(a, b) = depth(a) + depth(b) − 2 · depth(meet). No extra table is needed.

    **Edge cases:** a is an ancestor of b. Then step 2 answers. With n = 1 every jump stays at the root.

    **Alternative:** walking up both ways at once is easier and costs O(depth). It is fine for shallow trees and too slow for a path of 2·10⁵ nodes with many questions.

    **Languages:** store the table by rows, `up[j][v]`. For n = 2·10⁵, one flat array of 18 · n entries of 4 bytes takes 14 MB in C++ or Rust. Python lists need several times more.
    """,
    code="""
    def jump_table(parent):
        up = [parent]
        while 1 << len(up) < len(parent):
            last = up[-1]
            up.append([last[last[v]] for v in range(len(parent))])
        return up

    def climb(up, v, steps):
        for j, row in enumerate(up):
            if steps >> j & 1:
                v = row[v]
        return v

    def meet(up, depth, a, b):
        if depth[a] < depth[b]:
            a, b = b, a
        a = climb(up, a, depth[a] - depth[b])
        if a == b:
            return a
        for row in reversed(up):
            if row[a] != row[b]:
                a, b = row[a], row[b]
        return up[0][a]

    def range_min(a, l, r):
        rows, width = [a], 1
        while 2 * width <= r - l + 1:
            last = rows[-1]
            rows.append([min(last[i], last[i + width]) for i in range(len(last) - width)])
            width *= 2
        return min(rows[-1][l], rows[-1][r - width + 1])

    parent = [0, 0, 0, 1, 1, 3, 5, 2]
    depth = [0, 1, 1, 2, 2, 3, 4, 2]
    up = jump_table(parent)
    print("3 above 6:", climb(up, 6, 3))
    print("6 and 4 meet at", meet(up, depth, 6, 4))
    print("6 and 7 meet at", meet(up, depth, 6, 7))
    print("5 and 3 meet at", meet(up, depth, 5, 3))
    print("min of positions 1-6:", range_min([4, 7, 5, 9, 6, 8, 3, 1], 1, 6))
    """,
    lines={
        5: "2ʲ⁺¹ steps are 2ʲ steps taken twice. This one line builds the whole table.",
        10: "Use exactly the jumps whose bits are set in `steps`.",
        17: "Bring both nodes to the same depth. Without it the later comparison has no meaning.",
        18: "One node may be an ancestor of the other. Step 3 would then climb too far.",
        21: "Jump only while they stay apart. Jumping onto a common ancestor could skip the lowest one.",
        23: "Both stand just below the meeting point, so one more step is needed.",
        31: "Two blocks of the same width: one from the left end, one ending at the right end. They may overlap. In real use you build `rows` once and keep it.",
    },
    predict=("Which jumps does `climb(up, 6, 3)` use, and through which nodes?",
             "3 is binary 11: first 1 step to node 5, then 2 steps to node 1."),
    blanks=[(5, "last[last[v]]", "How do you get twice the jump length?"), (17, "depth[a] - depth[b]", "How far must the deeper node climb?"),
            (21, "row[a] != row[b]", "When is it safe to jump with both?")],
    mistake=("""
    def jump_table(parent):
        up = [parent]
        while 1 << len(up) < len(parent):
            last = up[-1]
            up.append([last[last[v]] for v in range(len(parent))])
        return up

    def meet(up, a, b):
        if a == b:
            return a
        for row in reversed(up):
            if row[a] != row[b]:
                a, b = row[a], row[b]
        return up[0][a]

    parent = [0, 0, 0, 1, 1, 3, 5, 2]
    up = jump_table(parent)
    print("6 and 4 meet at", meet(up, 6, 4))
    print("6 and 7 meet at", meet(up, 6, 7))
    print("5 and 3 meet at", meet(up, 5, 3))
    """, "It says that 6 and 4 meet at 0, and that 5 and 3 meet at 0. The right answers are 1 and 3. The nodes started at different depths, so equal jumps compare the wrong ancestors.",
             "First lift the deeper node by the difference in depth. Then test whether the nodes are already equal."),
    checks=[
        ("You need the *sum* of positions l to r on a fixed array. Why not use the two overlapping blocks?",
         ["Sums are too large", "The overlap would be counted twice", "The table cannot store sums"], 1,
         "min(x, x) = x, but x + x ≠ x. For a fixed array, prefix sums answer sums in O(1)."),
        ("A tree has 10⁵ nodes. How many rows does the jump table need?", ["17", "10⁵", "2"], 0,
         "2¹⁷ = 131,072 is the first power of two above 10⁵, so the jumps 2⁰ to 2¹⁶ cover every depth."),
        ("In step 3, why go from long jumps to short ones?",
         ["It is faster", "Each jump is needed at most once, as in writing a number in binary from the top", "The order does not matter"], 1,
         "After the longest possible jump, the rest is smaller than that jump. Short jumps first could leave a rest that no single remaining jump covers."),
    ],
    exit="B07-E03", transfer="B07-E20", prereqs=["B06-L07"],
    card=("How do you find the lowest common ancestor with jump tables?",
          "Lift the deeper node to equal depth. If they differ, jump with both from long to short while they stay different. Return the parent."),
    glossary={"lowest common ancestor": "the deepest node that lies above both given nodes, where a node also counts as above itself",
              "sparse table": "stored results for all blocks whose length is a power of two"},
)

lesson(
    id="B07-L04", title="A tree of partial results", skill="segment-tree", minutes=30,
    objective="Build a tree that stores a combined result per block, change one value and answer any range in O(log n), for every operation that can be combined from left to right.",
    retrieve=("A Fenwick tree answers prefix sums. Why does the trick prefix(r) − prefix(l − 1) not help for a maximum?",
              "A maximum cannot be subtracted. Knowing two prefix maxima does not tell you the maximum between them."),
    first="""
    Eight values: 5 2 7 1 4 3 8 6. Store the maximum of each pair: 5, 7, 4, 8. Then of each four: 7, 8. Then of all: 8. That is 7 extra numbers.

    What is the maximum of positions 1 to 4 (counting from 0), so of 2 7 1 4? Take the single 2, the pair (7, 1), and the single 4. Three stored numbers instead of four values. For a range of a million values it is about 40 stored numbers.

    Now the 7 becomes 0. Which stored numbers contain it? The pair becomes max(0, 1) = 1, the four becomes 5, the total stays 8. Three numbers, one per level.

    This structure is a **segment tree**. Any result can be stored that you can combine from two neighbouring blocks.
    """,
    build="""
    Keep everything in one array `tree`. The values stand at positions n to 2n − 1. Node i combines nodes 2i and 2i + 1.

    | node | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8–15 |
    |---|---|---|---|---|---|---|---|---|
    | covers | 0–7 | 0–3 | 4–7 | 0–1 | 2–3 | 4–5 | 6–7 | single values |
    | max | 8 | 7 | 8 | 5 | 7 | 4 | 8 | 5 2 7 1 4 3 8 6 |

    Query 1 to 4 works with the half-open node range [9, 13):

    | l | r | action |
    |---|---|---|
    | 9 | 13 | 9 is a right child: take 2, l = 10. 13 is odd: r = 12, take 4 |
    | 5 | 6 | 5 is a right child: take 7, l = 6 |
    | 3 | 3 | empty, stop |

    **Invariant:** the nodes already taken plus the nodes from l to r − 1 cover exactly the asked range.

    1. Build from the bottom: for i from n − 1 down to 1, combine the two children.
    2. Update: write the leaf, then repair each parent up to the root.
    3. Query: at both ends, take a node if its parent would reach outside. Then move both ends up one level.
    """,
    reason="""
    **Correct:** at the left end, a right child has a parent that also covers something left of the range. So this node must be taken now. Otherwise the parent does the job later. The right end is the mirror image.

    **Terminates:** l and r halve on each round, so there are at most log₂ n + 1 rounds.

    **Cost:** O(n) to build, O(log n) per change and per query, 2n stored results.

    **What can be stored:** every operation with (a ∘ b) ∘ c = a ∘ (b ∘ c). If the order matters, as when joining texts or applying steps one after another, collect the left pieces and the right pieces separately and join them at the end. Pieces from the right arrive in reverse order.

    | | Prefix table | Sparse table | Fenwick tree | Segment tree |
    |---|---|---|---|---|
    | Changes | no | no | O(log n) | O(log n) |
    | Sum | O(1) | no | O(log n) | O(log n) |
    | Minimum | no | O(1) | no | O(log n) |

    So the segment tree is the general tool, not always the best one. Without changes, simpler tables win.

    **Edge case:** the start value of a query must not influence the result: −∞ for maximum, 0 for sums, ∞ for minimum.

    **Languages:** this loop version is short and fast in all three. In Rust, a `Vec` with `usize` indices is enough. No linked nodes are needed.
    """,
    code="""
    class MaxTree:
        def __init__(self, values):
            self.n = len(values)
            self.tree = [None] * self.n + values
            for i in range(self.n - 1, 0, -1):
                self.pull(i)

        def pull(self, i):
            self.tree[i] = max(self.tree[2 * i], self.tree[2 * i + 1])

        def set(self, position, value):
            i = position + self.n
            self.tree[i] = value
            while i > 1:
                i //= 2
                self.pull(i)

        def query(self, left, right):
            best = float("-inf")
            l, r = left + self.n, right + self.n + 1
            while l < r:
                if l % 2 == 1:
                    best = max(best, self.tree[l])
                    l += 1
                if r % 2 == 1:
                    r -= 1
                    best = max(best, self.tree[r])
                l //= 2
                r //= 2
            return best

    tree = MaxTree([5, 2, 7, 1, 4, 3, 8, 6])
    print("max of 1-4:", tree.query(1, 4))
    tree.set(2, 0)
    print("position 2 becomes 0")
    print("max of 1-4:", tree.query(1, 4))
    print("max of 0-7:", tree.query(0, 7))
    """,
    lines={
        5: "From the bottom up, so both children are ready before their parent.",
        9: "This line defines what a block stores. For minimum or sum, change the operation here and in the query, and the start value on line 19.",
        14: "Repair every block that contains the changed position. Without this loop, large blocks keep the old maximum.",
        20: "The right end becomes exclusive. This makes the test for an empty range simple: l = r.",
        22: "An odd node is a right child. Its parent also covers a position left of the range.",
        26: "Step back first, then read, because r is exclusive.",
    },
    predict=("Position 2 changes from 7 to 0. Which stored numbers change?",
             "The leaf, the pair 2–3 (7 becomes 1) and the four 0–3 (7 becomes 5). The root stays 8, but it is still recomputed."),
    blanks=[(9, "self.tree[2 * i], self.tree[2 * i + 1]", "Which two blocks make up block i?"), (15, "i //= 2", "Where is the parent?"),
            (22, "l % 2 == 1", "When must the left node be taken now?")],
    mistake=("""
    class MaxTree:
        def __init__(self, values):
            self.n = len(values)
            self.tree = [None] * self.n + values
            for i in range(self.n - 1, 0, -1):
                self.tree[i] = max(self.tree[2 * i], self.tree[2 * i + 1])

        def set(self, position, value):
            self.tree[position + self.n] = value

        def query(self, left, right):
            best = float("-inf")
            l, r = left + self.n, right + self.n + 1
            while l < r:
                if l % 2 == 1:
                    best = max(best, self.tree[l])
                    l += 1
                if r % 2 == 1:
                    r -= 1
                    best = max(best, self.tree[r])
                l //= 2
                r //= 2
            return best

    tree = MaxTree([5, 2, 7, 1, 4, 3, 8, 6])
    print("max of 1-4:", tree.query(1, 4))
    tree.set(2, 0)
    print("position 2 becomes 0")
    print("max of 1-4:", tree.query(1, 4))
    print("max of 0-7:", tree.query(0, 7))
    """, "The second answer is still 7. The leaf is 0, but the pair above it still stores 7.",
             "After writing the leaf, recompute its parent, then the next parent, up to node 1."),
    checks=[
        ("Which of these results can *not* be combined from two halves without extra information?",
         ["the sum", "the most frequent value", "the smallest value together with how often it occurs"], 1,
         "A value can be second in both halves and first overall. The smallest value with its count combines well."),
        ("The array never changes and you need 10⁶ range minima. What fits best?", ["segment tree", "sparse table", "Fenwick tree"], 1,
         "Without changes, the sparse table answers each question in O(1)."),
        ("You store the text of each block and join texts. What must the query do differently?",
         ["Nothing", "Keep left pieces and right pieces apart, and put each new right piece in front"], 1,
         "At the right end the pieces appear from right to left, so order matters."),
    ],
    exit="B07-E04", prereqs=["B06-L03"],
    card=("What must be true about an operation so that a segment tree can answer it for ranges?",
          "Two neighbouring blocks can be combined, and grouping does not matter: (a∘b)∘c = a∘(b∘c). Swapping the order need not be allowed."),
    glossary={"leaf": "a node that stores one single value", "associative": "grouping does not change the result: (a∘b)∘c = a∘(b∘c)"},
)

lesson(
    id="B07-L05", title="Only the interesting coordinates", skill="compression-sweep", minutes=28,
    objective="Replace huge coordinates by their rank, sweep over the places where something changes, and keep real lengths apart from ranks.",
    retrieve=("How does a difference array record that positions l to r − 1 all gain 1?",
              "+1 at l and −1 at r. A running sum then gives the value at every position."),
    first="""
    Three lamps light parts of a road: metre 10 to 1,000,000, metre 500,000 to 2,000,000, and metre 3,000,000 to 3,000,005. How many metres are lit?

    An array with three million entries would work, but almost all of its entries are copies of their neighbour. Something changes at only six places: 10, 500,000, 1,000,000, 2,000,000, 3,000,000 and 3,000,005. Between two such places the number of lamps is constant.

    So number these places 0 to 5. That is **coordinate compression**. Then walk over them from left to right and keep the number of lamps that are on. That is a **sweep**. The stretch between place 3 and place 4 is dark, and it is a million metres long. The rank tells you the order. It does not tell you the length.
    """,
    build="""
    **Input:** intervals [start, end). **Output:** the lit length and the largest number of lamps at one point.

    | Rank | Place | Change | Lamps on until the next place | Length | Lit so far |
    |---|---|---|---|---|---|
    | 0 | 10 | +1 | 1 | 499,990 | 499,990 |
    | 1 | 500,000 | +1 | 2 | 500,000 | 999,990 |
    | 2 | 1,000,000 | −1 | 1 | 1,000,000 | 1,999,990 |
    | 3 | 2,000,000 | −1 | 0 | 1,000,000 | 1,999,990 |
    | 4 | 3,000,000 | +1 | 1 | 5 | 1,999,995 |
    | 5 | 3,000,005 | −1 | 0 | none | 1,999,995 |

    **Invariant:** after handling place i, the counter equals the number of intervals that contain every point between place i and place i + 1.

    1. Collect all starts and ends. Sort them and remove repeats.
    2. Map each place to its rank.
    3. Add +1 at the rank of each start and −1 at the rank of each end.
    4. Walk over the ranks. Update the counter, then use the *real* distance to the next place.

    In two dimensions, sweep over x and keep a Fenwick or segment tree over the ranks of y.
    """,
    reason="""
    **Correct:** the set of active intervals changes only at a start or an end. So between two neighbouring places every point has the same count, and one test decides the whole stretch.

    **Terminates:** there are at most 2n places.

    **Cost:** O(n log n) for sorting and O(n) for the walk. The size of the coordinates no longer matters.

    **Ties:** with half-open intervals, an end and a start at the same place cancel out. Adding both changes before looking at the counter makes the order irrelevant. If the intervals are *closed*, a point can belong to one that ends and one that starts there. Then handle starts before ends, or use end + 1 for whole numbers.

    **What compression keeps and loses:** order and equality stay the same. Distances and sums do not. Always ask which of the two your formula needs.

    **Alternative:** sort by start and merge overlapping intervals. That is shorter for the lit length alone, but it cannot tell where at least two lamps shine.

    **Counterexample:** adding up the lengths of the intervals gives 2,499,995, because the stretch with two lamps is counted twice.

    **Languages:** Python can use a dictionary for ranks. In C++ and Rust, sort, `unique` or `dedup`, and then a binary search are usually faster than a hash map.
    """,
    code="""
    lamps = [(10, 1_000_000), (500_000, 2_000_000), (3_000_000, 3_000_005)]

    places = sorted({x for lamp in lamps for x in lamp})
    rank = {x: i for i, x in enumerate(places)}
    change = [0] * len(places)
    for start, end in lamps:
        change[rank[start]] += 1
        change[rank[end]] -= 1

    lit = on = most = 0
    for i in range(len(places) - 1):
        on += change[i]
        length = places[i + 1] - places[i]
        most = max(most, on)
        if on > 0:
            lit += length
        print(f"{places[i]:>9} to {places[i + 1]:>9}: {on} on, {length} m")
    print("lit metres:", lit)
    print("most lamps at one point:", most)
    """,
    lines={
        3: "The set removes repeats, so equal places share one rank. Sorting makes the ranks follow the road.",
        8: "The change happens at the end itself, because the interval does not include it.",
        11: "There is one stretch less than places. After the last place every lamp is off.",
        12: "First apply the changes at this place, then look at the stretch behind it.",
        13: "The real length. This is the only line that still needs the original coordinates.",
        15: "To ask for \"at least two lamps\", change only this test.",
    },
    predict=("What would the program print as `lit` if line 13 were `length = 1`?",
             "4. It would count lit *stretches*, not metres."),
    blanks=[(3, "sorted({x for lamp in lamps for x in lamp})", "Which places matter, and in which order?"), (8, "-= 1", "What happens where a lamp ends?"),
            (13, "places[i + 1] - places[i]", "How long is this stretch really?")],
    mistake=("""
    lamps = [(10, 1_000_000), (500_000, 2_000_000), (3_000_000, 3_000_005)]

    places = sorted({x for lamp in lamps for x in lamp})
    rank = {x: i for i, x in enumerate(places)}
    lit = [False] * len(places)
    for start, end in lamps:
        for i in range(rank[start], rank[end]):
            lit[i] = True
    print("lit metres:", sum(lit))
    """, "It prints 4. After compression each stretch became one cell, whatever its length.",
             "Weight every cell with its real length, `places[i + 1] - places[i]`. Ranks are for order, never for distance."),
    checks=[
        ("You want to count pairs i < j with a[i] > a[j], and values go up to 10⁹. Is replacing values by ranks safe?",
         ["Yes, only comparisons matter", "No, the differences change"], 0,
         "The question uses only order, and ranks keep the order. Equal values must get equal ranks."),
        ("One closed interval ends at 7 and another starts at 7. How many cover the point 7?", ["1", "2", "0"], 1,
         "Closed intervals include their ends. So the start must be counted before the end is removed."),
        ("What is the most stretches that 10⁵ intervals can create?", ["10⁵", "about 2·10⁵", "10¹⁰"], 1,
         "Each interval adds at most two places, and stretches lie between neighbouring places."),
    ],
    exit="B07-E05", prereqs=["B03-L06", "B04-L04"],
    card=("What does coordinate compression keep, and what does it lose?",
          "It keeps order and equality. It loses distances, so multiply by the real length of each stretch."),
    glossary={"rank": "the position of a value in the sorted list of different values", "sweep": "handling events in sorted order while keeping the current state"},
)

lesson(
    id="B07-L06", title="How a string overlaps itself", skill="string-borders", minutes=30,
    objective="Compute for each prefix the longest proper prefix that is also its suffix, and use this table to search a text without ever stepping back.",
    retrieve=("A naive search tries every start in the text. What is its worst case for a text of n and a pattern of m characters?",
              "About n · m comparisons, for example with a text of only `a` and a pattern of many `a` followed by `b`."),
    first="""
    Search `aabaaa` in the text `aabaabaaa`. The first five characters agree: `aabaa`. The sixth is `b`, but the pattern wants `a`. Must you start again at the second character of the text?

    No. You have just read `aabaa`, and it ends with `aa`, which is also how the pattern begins. So two characters of a later match are already done. Continue by comparing the `b` with the third character of the pattern. It fits, and the search goes on.

    A string that is both a beginning and an ending of a longer string is called a **border**. The borders of `aabaa` are `aa` and `a`. For each beginning of the pattern we store the length of its longest border. The text is then read exactly once.
    """,
    build="""
    `border[i]` is the length of the longest border of the first i + 1 characters, not counting the whole prefix itself.

    | i | 0 | 1 | 2 | 3 | 4 | 5 |
    |---|---|---|---|---|---|---|
    | character | a | a | b | a | a | a |
    | longest border | none | a | none | a | aa | aa |
    | border[i] | 0 | 1 | 0 | 1 | 2 | 2 |

    How is the last entry found? Before it, k = 2. The new character `a` must equal pattern[2] = `b`. It does not. Fall back to the next shorter border: k = border[1] = 1. Now pattern[1] = `a` fits, so k = 2.

    **Invariant:** before each new character, k is the length of the longest border (or match) that ends at the previous character.

    1. Start with k = 0.
    2. For each new character: while k > 0 and it does not fit pattern[k], set k = border[k − 1].
    3. If it fits pattern[k], add 1 to k.
    4. Store k. In a search, k = m means a match ends here. Then continue with k = border[m − 1].
    """,
    reason="""
    **Why falling back is complete:** every border of a border is again a border. So the chain k, border[k − 1], border[border[k − 1] − 1], … lists *all* borders from long to short. The first one that can be extended gives the longest new border.

    **Terminates and cost:** k grows by at most 1 per character, and each fall-back lowers it by at least 1. So there are at most n fall-backs in total, and the time is O(n + m), whatever the characters are.

    **Period:** if a string of length n has a border of length b, it repeats with period n − b. It consists of whole copies only if n − b divides n. `abaab` has the border `ab` and period 3, but it is not made of whole copies.

    **Overlapping matches:** after a match, do not reset to 0. In `aaaa` the pattern `aa` occurs three times. With a reset you find two.

    **Alternative:** hashing compares blocks in O(1) and is more flexible, but two different strings can share a hash value. The border table is exact.

    **Languages:** Python's `text.find` is fast and right for one search. The table pays off for border questions. In C++ and Rust, work on bytes. Rust's `chars()` gives no index access.
    """,
    code="""
    def borders(pattern):
        border = [0] * len(pattern)
        k = 0
        for i in range(1, len(pattern)):
            while k > 0 and pattern[i] != pattern[k]:
                k = border[k - 1]
            if pattern[i] == pattern[k]:
                k += 1
            border[i] = k
        return border

    def find_all(text, pattern):
        border = borders(pattern)
        starts, k = [], 0
        for i, letter in enumerate(text):
            while k > 0 and letter != pattern[k]:
                k = border[k - 1]
            if letter == pattern[k]:
                k += 1
            if k == len(pattern):
                starts.append(i - k + 1)
                k = border[k - 1]
        return starts

    print("borders of aabaaa:", borders("aabaaa"))
    print("aabaaa in aabaabaaa:", find_all("aabaabaaa", "aabaaa"))
    print("aa in aaaa:", find_all("aaaa", "aa"))
    """,
    lines={
        4: "Start at 1. The first character has no proper border, and comparing it with itself would give a wrong 1.",
        5: "`while`, not `if`. One fall-back may not be enough.",
        6: "The next shorter border of the part that already fits. Setting k = 0 would lose possible matches.",
        18: "`pattern[k]` is always a valid index, because k is lowered right after each full match.",
        21: "The match ends at i and has length k.",
        22: "Keep the longest border, so that overlapping matches are found.",
    },
    predict=("What is the border table of `abab`?",
             "0, 0, 1, 2. `aba` has the border `a`, and `abab` has the border `ab`."),
    blanks=[(6, "border[k - 1]", "What is the next shorter candidate?"), (9, "border[i] = k", "What have we just found out about the prefix ending at i?"),
            (22, "border[k - 1]", "Which part of this match can already belong to the next one?")],
    mistake=("""
    def find_all(text, pattern):
        starts, k = [], 0
        for i, letter in enumerate(text):
            if letter != pattern[k]:
                k = 0
            if letter == pattern[k]:
                k += 1
            if k == len(pattern):
                starts.append(i - k + 1)
                k = 0
        return starts

    print("aabaaa in aabaabaaa:", find_all("aabaabaaa", "aabaaa"))
    print("aa in aaaa:", find_all("aaaa", "aa"))
    """, "It finds no match in the first text and only [0, 2] in the second. After a mismatch it forgets that `aa` was already read.",
             "On a mismatch or after a full match, continue with the longest border instead of 0."),
    checks=[
        ("A string of length 12 has a longest border of length 8. What is its smallest period?", ["8", "4", "12"], 1,
         "Period = 12 − 8 = 4. Since 4 divides 12, the string is three copies of its first 4 characters."),
        ("Why is the total time linear although there is a `while` inside the `for`?",
         ["The while loop runs at most once per character", "k rises at most n times in total, so it can fall at most n times"], 1,
         "A single character can cause many fall-backs, but they use up earlier increases."),
        ("What is the border table of `aaaa`?", ["0 1 2 3", "0 1 1 1", "1 2 3 4"], 0,
         "A border may overlap itself, but it must be shorter than the string."),
    ],
    exit="B07-E06", prereqs=["B01-L04"],
    card=("What does border[i] store, and what do you do on a mismatch after k matching characters?",
          "The longest proper prefix of pattern[0..i] that is also its suffix. On a mismatch set k = border[k − 1] and try again."),
    glossary={"border": "a string that is both a proper prefix and a suffix of another string", "period": "a shift p with s[i] = s[i + p] for all valid i"},
)

lesson(
    id="B07-L07", title="Answer the questions in a better order", skill="offline-queries", minutes=28,
    objective="Read all questions first, sort them so that a simple structure only ever grows, and still print the answers in the original order.",
    retrieve=("Which kind of change is easy for a DSU or a counting structure, adding or removing?",
              "Adding. A DSU cannot remove at all, and many structures are simplest when elements are only added."),
    first="""
    Values: 3 1 4 1 5 2, at positions 1 to 6. Three questions (l, r, x), each asking "how many values at positions l to r are at most x?": (1, 4, 4), (1, 6, 1), (2, 6, 3).

    Answer them by growing x. For x = 1, mark the positions with values up to 1: positions 2 and 4. Question (1, 6, 1): two marks. For x = 3, also mark positions 6 (value 2) and 1 (value 3). Question (2, 6, 3): marks at 2, 4 and 6, so three. For x = 4, also mark position 3. Question (1, 4, 4): four marks.

    No mark was ever removed. Each question became "how many marks between l and r?". That is an ordinary range sum. This works only because all questions were known at the start. Such a solution is called **offline**.
    """,
    build="""
    **Input:** the values, then q questions (l, r, x). **Output:** one count per question, in input order.

    | Step | x | New marks at | Marks in l to r | Goes to answer |
    |---|---|---|---|---|
    | 1 | 1 | 2, 4 | (1, 6): 2 | 2nd |
    | 2 | 3 | 6, 1 | (2, 6): 3 | 3rd |
    | 3 | 4 | 3 | (1, 4): 4 | 1st |

    **Invariant:** when a question with threshold x is answered, exactly the positions with a value ≤ x are marked.

    1. Read everything. Give each question its number.
    2. Sort the positions by value and the questions by x.
    3. For each question in this order, mark all positions with a value ≤ x that are not marked yet.
    4. Count the marks from l to r with a Fenwick tree and store the result under the question's number.
    5. Print the stored answers in order.

    **Choosing the order:** ask which part of the question makes the structure grow. Common choices are a threshold, the right end r, or time read backwards.
    """,
    reason="""
    **Correct:** the questions do not influence each other, so any order gives the same answers. The invariant holds because both lists are sorted by the same number and the pointer never goes back.

    **Terminates:** each position is marked once, each question is answered once.

    **Cost:** sorting takes O(n log n + q log q). Then there are n marks and q range sums, each O(log n). For n = q = 2·10⁵ that is about 10⁷ steps.

    **Compare:** scanning each range costs O(n · q), about 4·10¹⁰ steps.

    **When it fails:** if the next question depends on the previous answer (**online** questions), you cannot sort. If values change between questions, the order in time matters, and you need more than sorting.

    **Sorting by right end:** when all positions up to r have been read, you may store information at the *last* occurrence of each value. Then a question about l to r becomes a sum over positions ≥ l.

    **Edge case:** several questions with the same x. The pointer stays, and all of them see the same marks.

    **Languages:** sort indices, not the questions themselves, if you want to keep the input order. In Python, `sorted(range(q), key=...)`. In C++ and Rust, sort a vector of indices with a comparison or `sort_by_key`.
    """,
    code="""
    def count_at_most(values, questions):
        n = len(values)
        tree = [0] * (n + 1)

        def mark(i):
            while i <= n:
                tree[i] += 1
                i += i & -i

        def marks_up_to(i):
            total = 0
            while i > 0:
                total += tree[i]
                i -= i & -i
            return total

        by_value = sorted(range(1, n + 1), key=lambda i: values[i - 1])
        by_limit = sorted(range(len(questions)), key=lambda j: questions[j][2])
        answers = [0] * len(questions)
        done = 0
        for j in by_limit:
            l, r, x = questions[j]
            while done < n and values[by_value[done] - 1] <= x:
                mark(by_value[done])
                done += 1
            answers[j] = marks_up_to(r) - marks_up_to(l - 1)
            print(f"question {j + 1}: x = {x}, {done} marks set")
        return answers

    print(count_at_most([3, 1, 4, 1, 5, 2], [(1, 4, 4), (1, 6, 1), (2, 6, 3)]))
    """,
    lines={
        17: "Sort positions, not values. The tree needs to know *where* to set a mark.",
        18: "Sort question numbers, so that each answer can go back to its place.",
        20: "`done` only moves forwards. That is why all marking together costs n steps, not n per question.",
        23: "`<=` because values equal to x count. With `<` the first answer would be 3, because the value 4 is lost.",
        26: "Store the answer under the original number. Appending it here would print the answers in the order of x.",
    },
    predict=("Which question is answered first, and how many marks are set at that moment?",
             "Question 2 with x = 1. Two marks are set, at positions 2 and 4."),
    blanks=[(18, "questions[j][2]", "Which part of a question makes the marks grow?"), (23, "<= x", "Which values count?"),
            (26, "answers[j]", "Where does this answer belong?")],
    mistake=("""
    def count_at_most(values, questions):
        n = len(values)
        marked = [0] * (n + 1)
        by_value = sorted(range(1, n + 1), key=lambda i: values[i - 1])
        answers = []
        done = 0
        for l, r, x in sorted(questions, key=lambda question: question[2]):
            while done < n and values[by_value[done] - 1] <= x:
                marked[by_value[done]] = 1
                done += 1
            answers.append(sum(marked[l:r + 1]))
        return answers

    print(count_at_most([3, 1, 4, 1, 5, 2], [(1, 4, 4), (1, 6, 1), (2, 6, 3)]))
    """, "It prints [2, 3, 4] instead of [4, 2, 3]. Each number is right, but the list is in the order of x, so every question gets the answer of another one.",
             "Carry the original index with each question and store the answer there. Print only at the end."),
    checks=[
        ("Each question is encrypted with the previous answer. Can you still sort the questions?", ["Yes", "No"], 1,
         "You learn a question only after answering the one before it. That is an online problem."),
        ("How often can the inner `while` loop run in total?", ["n times", "n · q times", "q times"], 0,
         "Each run marks a new position, and `done` never decreases."),
        ("The questions ask for values *at least* x. What is the smallest change?",
         ["Sort both lists from large to small and mark values ≥ x", "It cannot be done offline"], 0,
         "Going down in x, the marked set grows again. You could also count values ≤ x − 1 and subtract."),
    ],
    exit="B07-E07", transfer="B07-E21", prereqs=["B06-L03"],
    card=("When can you answer queries offline, and what must you not forget?",
          "When all queries are known in advance and do not depend on earlier answers. Store each answer under its original index."),
    glossary={"offline": "all questions are read before any is answered", "online": "each question must be answered before the next one is known"},
)

lesson(
    id="B07-L08", title="Words that share their beginnings", skill="tries", minutes=25,
    objective="Store many words in a tree of characters, count words by prefix in time that depends only on the prefix, and tell a stored word from a mere beginning.",
    retrieve=("You keep n words in a Python set. How do you find out how many start with `ca`?",
              "You must look at every word. A set answers only whether one exact word is present."),
    first="""
    Five words: car, cart, care, do, dog. Write them as paths of letters from one starting point. The words car, cart and care share the path c–a–r. After that, cart goes on with t and care with e. The words do and dog share d–o.

    Written separately the words have 16 letters. The tree has only 8 letter nodes.

    Now write on every node how many words pass through it. Node c–a has 3. So three words start with `ca`, and you found that by following two letters.

    Is `ca` itself a stored word? The path exists, but no word *ends* there. So each node also needs a second number: how many words end here. This tree is called a **trie**.
    """,
    build="""
    Each node stores its children by letter, `through` (words that pass or end here) and `ends` (words that end here).

    | Path | through | ends |
    |---|---|---|
    | c | 3 | 0 |
    | ca | 3 | 0 |
    | car | 3 | 1 |
    | cart | 1 | 1 |
    | care | 1 | 1 |
    | d | 2 | 0 |
    | do | 2 | 1 |
    | dog | 1 | 1 |

    **Invariant:** `through[v]` equals `ends[v]` plus the `through` values of all children.

    1. Insert: start at the root. For each letter, go to the child and create it if it is missing. Add 1 to `through`. At the last node add 1 to `ends`.
    2. Look up a prefix: follow the letters. If a child is missing, the answer is 0. Otherwise read `through`.
    3. Look up a word: the same walk, but read `ends`.

    Numbers can be stored in the same way. Write each one with a fixed number of bits, from the highest to the lowest. Then a node stands for all numbers with the same leading bits.
    """,
    reason="""
    **Correct:** each prefix of the stored words corresponds to exactly one node, because at every node there is at most one child per letter. A word passes through the node of each of its prefixes, so `through` counts exactly the words with that prefix.

    **Terminates:** each step uses one letter.

    **Cost:** O(L) per word or prefix of length L, independent of the number of words. Memory is one node per different prefix, at most the total number of letters.

    **Memory in practice:** a table of 26 children per node with 4 bytes each needs about 104 MB for 10⁶ nodes. Dictionaries or sorted child lists are smaller when most nodes have one child, but slower.

    **Alternative:** sort the words and use binary search. All words with a common prefix stand next to each other. That is compact and quick to write, but adding words later is expensive.

    **Edge cases:** repeated words raise the counts but add no nodes. The empty prefix belongs to every word, so the root should count all of them.

    **Deleting:** walk the path and subtract 1. Nodes with `through` = 0 must then be treated as missing.

    **Languages:** avoid one object with pointers per node. Keep parallel arrays and use node numbers. In Rust this also avoids `Option<Box<Node>>` and its borrow problems.
    """,
    code="""
    class Trie:
        def __init__(self):
            self.child, self.through, self.ends = [{}], [0], [0]

        def insert(self, word):
            v = 0
            self.through[v] += 1
            for letter in word:
                if letter not in self.child[v]:
                    self.child[v][letter] = len(self.child)
                    self.child.append({})
                    self.through.append(0)
                    self.ends.append(0)
                v = self.child[v][letter]
                self.through[v] += 1
            self.ends[v] += 1

        def find(self, text):
            v = 0
            for letter in text:
                if letter not in self.child[v]:
                    return None
                v = self.child[v][letter]
            return v

    trie = Trie()
    for word in ["car", "cart", "care", "do", "dog"]:
        trie.insert(word)
    print("letter nodes:", len(trie.child) - 1)
    for text in ["ca", "car", "do", "cat"]:
        v = trie.find(text)
        if v is None:
            print(text, "-> no word starts with it")
        else:
            print(text, "-> prefix of", trie.through[v], "words, stored", trie.ends[v], "times")
    """,
    lines={
        3: "Parallel lists instead of node objects. Node 0 is the root and stands for the empty prefix.",
        9: "Create a node only if this prefix is new. Creating it always would cut off the words stored below.",
        15: "Count on arrival at each node, so `through` includes the words that end there.",
        16: "Only the last node gets the end mark. This tells `car` from `ca`.",
        22: "A missing letter means no stored word has this prefix. Do not create nodes while searching.",
    },
    predict=("After inserting `car`, `cart` and `care`, how many nodes does inserting `cat` add?",
             "One. The path c–a exists, only the t below it is new."),
    blanks=[(9, "letter not in self.child[v]", "When is a new node needed?"), (15, "self.through[v] += 1", "What does each visited node count?"),
            (16, "self.ends[v]", "Where does the word stop?")],
    mistake=("""
    class Trie:
        def __init__(self):
            self.child = [{}]

        def insert(self, word):
            v = 0
            for letter in word:
                if letter not in self.child[v]:
                    self.child[v][letter] = len(self.child)
                    self.child.append({})
                v = self.child[v][letter]

        def contains(self, word):
            v = 0
            for letter in word:
                if letter not in self.child[v]:
                    return False
                v = self.child[v][letter]
            return True

    trie = Trie()
    for word in ["car", "cart", "care", "do", "dog"]:
        trie.insert(word)
    for word in ["ca", "car", "do", "cat"]:
        print(word, "stored:", trie.contains(word))
    """, "It says that `ca` is stored. The path exists because of `car`, but nobody inserted `ca`.",
             "Mark the node where a word ends, and test that mark. A path alone proves only a prefix."),
    checks=[
        ("10⁶ words are stored. How long does it take to count the words that start with `ca`?",
         ["10⁶ steps", "2 steps", "about 20 steps"], 1,
         "The cost depends only on the length of the prefix."),
        ("The same word is inserted three times. What changes after the first time?",
         ["New nodes appear", "Only the counters on its path"], 1,
         "All its prefixes already have nodes."),
        ("Numbers up to 1000 are stored bit by bit. Why must all of them use the same number of bits?",
         ["To save memory", "So that a node always stands for the same leading bit positions"], 1,
         "Without leading zeros, 1 and 1000 would share their first step although their highest bits have different weights."),
    ],
    exit="B07-E08", transfer="B07-E19", prereqs=["B03-L01", "B01-L04"],
    card=("Which two counters does a trie node need, and what does each one answer?",
          "`through`: how many words have this prefix. `ends`: how many times exactly this word is stored."),
    glossary={"trie": "a tree in which each path from the root spells a prefix", "prefix": "the first letters of a word, from none to all of them"},
)

from authoring import lesson

lesson(
    id="B09-L01", title="Cut the tree into long chains", skill="heavy-light", minutes=40,
    objective="Answer questions about the route between two tree nodes, with changes in between, by splitting the tree into chains that lie next to each other in one array.",
    retrieve=("A segment tree holds an array. What do a point change and a range maximum cost?",
              "O(log n) each. But the range must be contiguous in the array."),
    first="""
    Eight pumping stations form a tree. Station 0 is at the top. The parents of 1 to 7 are 0, 0, 1, 1, 3, 2 and 5. Each station has a load, loads change all the time, and we want the highest load on the route from 7 to 6.

    The route is 7, 5, 3, 1, 0, 2, 6. In a plain numbering it is scattered. A segment tree needs contiguous ranges.

    So choose the numbering cleverly. From each station, continue with the child that has the *largest* subtree. That gives the chain 0, 1, 3, 5, 7. The leftovers form the chains 4 and 2, 6. Write the chains one after the other: 0 1 3 5 7 | 4 | 2 6.

    Now the route from 7 to 6 consists of two contiguous pieces: positions 0 to 4 and positions 6 to 7. Two range questions replace a walk over seven stations.
    """,
    build="""
    The edge to the largest child is **heavy**, all other edges are **light**. `top[v]` is the first node of v's chain and `pos[v]` its place in the array.

    | v | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
    |---|---|---|---|---|---|---|---|---|
    | size | 8 | 5 | 2 | 3 | 1 | 2 | 1 | 1 |
    | heavy child | 1 | 3 | 6 | 5 | – | 7 | – | – |
    | top | 0 | 0 | 2 | 0 | 4 | 0 | 2 | 0 |
    | pos | 0 | 1 | 6 | 2 | 5 | 3 | 7 | 4 |

    Question for the route a … b:

    1. While `top[a]` and `top[b]` differ, take the node whose chain *top* is deeper. Call it a.
    2. Ask for the range `pos[top[a]] … pos[a]`, then jump to `parent[top[a]]`.
    3. When both are on the same chain, ask for the range between their positions. The upper one of the two is the lowest common ancestor.

    For 7 and 6: the chain of 6 starts at 2, which is deeper than 0. Ask for positions 6 … 7 and jump to 0. Now 7 and 0 share a chain. Ask for 0 … 4.

    **Invariant:** the nodes of the route that were not asked yet are exactly the route between the current a and b.
    """,
    reason="""
    **Few chains:** going down over a light edge from v to a child c means that another child is at least as large. So the subtree of c has less than half the size of the subtree of v. Starting with n, this can happen at most log₂ n times. A route therefore meets O(log n) chains.

    **Why compare the tops?** Suppose chain tops differ, and top[a] is at least as deep as top[b]. Then the lowest common ancestor is not on a's chain below or at its top. So the whole piece from top[a] to a belongs to the route. Comparing the depths of a and b themselves can jump over the common ancestor.

    **Cost:** O(n) to prepare. A change is one point change, O(log n). A question asks O(log n) ranges at O(log n) each, so O(log² n). For n = 10⁵ this is in practice often below 100 steps.

    **When you do not need it:** without changes, binary lifting answers maxima on routes. For *sums* with changes, the sum from the root to each node can be kept with a Fenwick tree over an Euler order, because sums can be subtracted. Maxima cannot, and that is where chains are worth the effort.

    **Values on edges:** store the value of an edge at its lower node. On the final chain the upper node is the common ancestor. Its edge leads out of the route and must be skipped, so the range starts one position later.

    **Subtrees come free** if the chains are numbered in depth-first order with the heavy child first: a subtree is then a contiguous range as well.

    **Languages:** compute sizes over a list of nodes instead of recursion. A line of 2·10⁵ nodes is one single chain, and a recursive version overflows the stack exactly there.
    """,
    code="""
    parent = [-1, 0, 0, 1, 1, 3, 2, 5]           # every parent has a smaller number
    load = [4, 2, 9, 1, 8, 3, 5, 6]
    n = len(parent)
    size, heavy, depth = [1] * n, [-1] * n, [0] * n
    for v in range(n - 1, 0, -1):
        size[parent[v]] += size[v]
    for v in range(1, n):
        p = parent[v]
        depth[v] = depth[p] + 1
        if heavy[p] == -1 or size[v] > size[heavy[p]]:
            heavy[p] = v
    top, pos, placed = [0] * n, [0] * n, 0
    for v in range(n):
        if v == 0 or heavy[parent[v]] != v:      # v starts a chain
            u = v
            while u != -1:
                top[u], pos[u] = v, placed
                placed, u = placed + 1, heavy[u]
    tree = [0] * (2 * n)
    def change(v, x):
        i = n + pos[v]
        tree[i] = x
        while i > 1:
            i //= 2
            tree[i] = max(tree[2 * i], tree[2 * i + 1])
    def block(l, r):
        l, r, best = l + n, r + n, 0
        while l <= r:
            best = max(best, tree[l], tree[r])
            l, r = (l + 1) // 2, (r - 1) // 2
        return best
    def highest(a, b):
        best = 0
        while top[a] != top[b]:
            if depth[top[a]] < depth[top[b]]:
                a, b = b, a
            best = max(best, block(pos[top[a]], pos[a]))
            a = parent[top[a]]
        return max(best, block(min(pos[a], pos[b]), max(pos[a], pos[b])))

    for v in range(n):
        change(v, load[v])
    print("route 7-6:", highest(7, 6), " route 4-7:", highest(4, 7))
    change(2, 0)
    print("route 7-6 after station 2 is off:", highest(7, 6))
    """,
    lines={
        5: "Children have larger numbers than parents here, so counting down finishes every subtree before its parent. In general use a visiting order.",
        10: "The heavy child is the one with the most nodes below it, not the one with the largest load or depth. The proof about halving needs sizes.",
        14: "A chain starts at the root and at every node that is not the heavy child of its parent.",
        17: "Follow heavy children without a gap, so the whole chain occupies neighbouring positions.",
        35: "Move the node whose chain starts deeper. Its chain cannot contain the common ancestor.",
        37: "Everything from the chain top down to a is on the route. One range question covers it.",
        38: "Continue above the chain. This crosses a light edge, so it happens at most log₂ n times per side.",
    },
    predict=("After station 2 is switched off, what is the highest load on the route from 7 to 6?",
             "6, at station 7. The route has the loads 6, 3, 1, 2, 4, 0 and 5."),
    blanks=[(10, "size[v] > size[heavy[p]]", "Which child continues the chain?"), (35, "depth[top[a]] < depth[top[b]]", "Which of the two nodes has to move?"),
            (38, "parent[top[a]]", "Where does the route go after this chain?")],
    mistake=("""
    parent = [-1, 0, 0, 1, 1, 3, 2, 5]
    load = [4, 2, 9, 1, 8, 3, 5, 6]
    top = [0, 0, 2, 0, 4, 0, 2, 0]
    depth = [0, 1, 1, 2, 2, 3, 2, 4]

    def chain_part(a):
        best = 0
        while True:
            best = max(best, load[a])
            if a == top[a]:
                return best, parent[a]
            a = parent[a]

    def highest(a, b):
        best = 0
        while a != -1 and b != -1 and top[a] != top[b]:
            if depth[a] < depth[b]:
                a, b = b, a
            part, a = chain_part(a)
            best = max(best, part)
        if a == -1 or b == -1:
            return best
        while a != b:
            if depth[a] < depth[b]:
                a, b = b, a
            best, a = max(best, load[a]), parent[a]
        return max(best, load[a])

    print("route 7-6:", highest(7, 6), " route 4-7:", highest(4, 7))
    load[2] = 0
    print("route 7-6 after station 2 is off:", highest(7, 6))
    """, "It moves the deeper *node* instead of the node with the deeper chain top. For 7 and 6 it runs through the whole chain of 7 past station 0 and never looks at stations 2 and 6, so it prints 6 instead of 9.",
             "Compare `depth[top[a]]` with `depth[top[b]]`."),
    checks=[
        ("A tree has 1,000,000 nodes. How many light edges can the way from a node to the root contain at most?", ["19", "1000", "999,999"], 0,
         "Each light edge at least halves the subtree size, and 2²⁰ > 1,000,000."),
        ("Values belong to edges and each is stored at its lower node. Which position is left out on the last chain?", ["The lower end", "The upper end", "None"], 1,
         "The upper end is the common ancestor. Its stored edge leads to its parent, which is not on the route."),
        ("The tree is a single line of 10⁵ nodes. How many chains are there?", ["1", "about 17", "10⁵"], 0,
         "Every node has one child, which is then the heavy one. This is the best case for questions and the worst case for recursion."),
    ],
    exit="B09-E01",
    card=("Why does a route in a tree with n nodes split into only O(log n) contiguous pieces?",
          "Chains follow the largest child. Leaving a chain downwards crosses a light edge, and that at least halves the subtree size."),
    glossary={"heavy edge": "the edge from a node to its child with the largest subtree", "light edge": "any other edge to a child"},
    prereqs=["B07-L03", "B07-L04"],
)

lesson(
    id="B09-L02", title="Divide a tree at its balance point", skill="centroid", minutes=38,
    objective="Count or optimise over all pairs of nodes by handling the paths through one well-chosen node, removing it and repeating on the pieces, in O(n log n) node visits.",
    retrieve=("Merge sort halves its input until single elements remain. How many levels are there, and what does one level cost?",
              "About log₂ n levels, and one level touches every element once."),
    first="""
    Seven houses: 0–1, 1–2, 2–3, 3–4, 2–5 and 5–6. How many pairs of houses are exactly 3 steps apart?

    Pick house 2 in the middle. Every pair is of one of two kinds. Either the path between them goes through house 2, or both houses are in the same piece after house 2 is removed. The pieces are {0, 1}, {3, 4} and {5, 6}.

    Paths through 2 are easy: from house 2, the pieces have the distances 2 and 1, 1 and 2, 1 and 2. A pair with total 3 needs 1 from one piece and 2 from *another* piece. There are 6 such pairs.

    The second kind is the same question again in three small trees with two houses each. None of them has a pair at distance 3. The answer is 6.

    House 2 was a good choice because every piece has at most half of the houses. Such a node is called a **centroid**.
    """,
    build="""
    1. Take a piece of the tree. Compute the subtree sizes from any start node.
    2. Walk from the start: as long as some child has more than half of the *piece*, go there. The node where this stops is the centroid.
    3. For each neighbour branch of the centroid, collect the distances to the centroid. First compare them with the counts from the earlier branches, then add them to the counts.
    4. Mark the centroid as removed. Repeat for every remaining neighbour piece.

    For house 2 as the centroid and k = 3, with `count` starting as {0: 1} for the centroid itself:

    | branch | distances | partners needed | found | count afterwards |
    |---|---|---|---|---|
    | 1, 0 | 1, 2 | 2, 1 | 0 | {0:1, 1:1, 2:1} |
    | 3, 4 | 1, 2 | 2, 1 | 2 | {0:1, 1:2, 2:2} |
    | 5, 6 | 1, 2 | 2, 1 | 4 | {0:1, 1:3, 2:3} |

    **Invariant:** when the centroid c is handled, all pairs whose path uses an already removed node have been counted, and no other pair has.
    """,
    reason="""
    **A centroid exists:** walk towards a child that holds more than half of the piece. This never turns back, since the other side then holds less than half. When it stops, no child branch has more than half, and the upper side has at most half, because we came from a node where our side had more than half.

    **Correct:** the path between two nodes of a piece either contains the centroid or it does not. In the second case both ends lie in the same remaining piece. So each pair is counted exactly once: at the first removed node on its path.

    **Different branches only:** two nodes of the *same* branch have distances a and b to the centroid, but their path does not go through it. Comparing before adding excludes them. The alternative is to count all pairs and subtract those within each branch.

    **Cost:** each removal at least halves the piece, so every node takes part in at most log₂ n + 1 rounds. With O(1) work per visit the total is O(n log n). Sorting inside a round makes it O(n log² n).

    **The usual slip:** using n instead of the size of the current piece in step 2. The answers stay correct, because any node may be removed. But on a line the pieces then shrink by one node at a time, and the cost becomes quadratic.

    **Alternatives:** for “exactly k edges” with small k, a tree DP with k + 1 counters per node costs O(n·k). Centroids are independent of k and work with weights.

    **For repeated questions,** store the chain of centroids of each node. There are at most log₂ n + 1 of them.

    **Languages:** write the size computation with a list, not recursion. Reuse one global array for the counts in C++ and Rust, and reset only the entries that you touched.
    """,
    code="""
    def pairs_at_distance(n, paths, k):
        near = [[] for _ in range(n)]
        for a, b in paths:
            near[a].append(b)
            near[b].append(a)
        removed = [False] * n

        def walk(start, skip):
            # (node, parent, distance) with parents first, removed nodes excluded
            order = [(start, skip, 0)]
            for v, p, d in order:
                order += [(w, v, d + 1) for w in near[v] if w != p and not removed[w]]
            return order

        found, todo = 0, [0]
        while todo:
            order = walk(todo.pop(), -1)
            size = {v: 1 for v, _, _ in order}
            for v, p, _ in reversed(order[1:]):
                size[p] += size[v]
            total, center = len(order), order[0][0]
            for v, _, _ in order:                    # the last node with more than half below it
                if 2 * size[v] > total:
                    center = v
            count = {0: 1}
            for branch in near[center]:
                if not removed[branch]:
                    far = [d + 1 for _, _, d in walk(branch, center)]
                    found += sum(count.get(k - d, 0) for d in far)
                    for d in far:
                        count[d] = count.get(d, 0) + 1
                    todo.append(branch)
            removed[center] = True
            print(f"piece of {total}: center {center}, pairs so far {found}")
        return found

    paths = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6)]
    print("answer:", pairs_at_distance(7, paths, 3))
    """,
    lines={
        12: "Removed nodes are walls. That is what cuts the tree into pieces.",
        21: "`total` is the size of this piece, not n. Halving works only relative to the piece.",
        23: "The nodes that contain more than half of the piece form a single way down from the start. The last of them in the list is its lower end, the centroid.",
        25: "The centroid itself has distance 0. Pairs that end in the centroid are found with this entry.",
        29: "First compare with the earlier branches only.",
        31: "Then add this branch. If the two steps are swapped, pairs inside the branch are counted too.",
        32: "The branch will be a piece of its own. It is walked later, when the centroid is already marked.",
    },
    predict=("The first center is 2 and all pieces then have two houses. How many lines starting with “piece” will be printed in total?",
             "Seven, one for each house. Every node becomes the center of some piece exactly once."),
    blanks=[(23, "2 * size[v] > total", "Which nodes have the majority of the piece below them?"), (29, "count.get(k - d, 0)", "How many earlier nodes complete the distance?"),
            (25, "{0: 1}", "What does the centroid itself contribute?")],
    mistake=("""
    def pairs_at_distance(n, paths, k):
        near = [[] for _ in range(n)]
        for a, b in paths:
            near[a].append(b)
            near[b].append(a)
        removed = [False] * n

        def walk(start, skip):
            order = [(start, skip, 0)]
            for v, p, d in order:
                order += [(w, v, d + 1) for w in near[v] if w != p and not removed[w]]
            return order

        found, todo = 0, [2]
        while todo:
            center = todo.pop()
            far = [d for _, _, d in walk(center, -1)]
            count = {}
            for d in far:
                found += count.get(k - d, 0)
                count[d] = count.get(d, 0) + 1
            removed[center] = True
            todo += [w for w in near[center] if not removed[w]]
        return found

    paths = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6)]
    print("answer:", pairs_at_distance(7, paths, 3))
    """, "It prints 9 instead of 6. All distances to the center go into one bag, so houses 0 and 1 are combined as 2 + 1 = 3 although they are neighbours.",
             "Combine only distances from different branches: compare a whole branch first, then add it."),
    checks=[
        ("How many centroids does each node belong to, as a member of their pieces, for n = 1000?", ["at most 10", "about 32", "up to 1000"], 0,
         "Piece sizes at least halve: 1000, 500, 250, …, 1. That is at most 10 pieces."),
        ("You remove an arbitrary node instead of the centroid. What happens?", ["Wrong counts", "Correct counts, possibly quadratic time", "Endless loop"], 1,
         "The splitting argument holds for any node. Only the size argument needs the centroid."),
        ("Two nodes in the same branch have distances 4 and 5 to the center. What is known about their own distance?", ["It is 9", "It is less than 9", "It is more than 9"], 1,
         "Their ways to the center share at least the edge to the branch, so the real path is shorter."),
    ],
    exit="B09-E02",
    card=("How does centroid decomposition count each pair of tree nodes exactly once?",
          "The pair is counted at the first removed node on its path. At that moment the two ends lie in different branches, or one end is that node."),
    glossary={"centroid": "a node whose removal leaves pieces with at most half of the nodes"},
    prereqs=["B07-L02"],
)

lesson(
    id="B09-L03", title="Keep every version", skill="persistent-structures", minutes=35,
    objective="Change a tree-shaped structure without destroying older versions by copying only the changed path, and combine two versions to answer range questions.",
    retrieve=("A point change in a segment tree over n positions alters some nodes. Which ones?",
              "Only the nodes on the way from the root to the leaf, about log₂ n + 1 of them. All others stay the same."),
    first="""
    Eight positions, one segment tree with 15 nodes. You change position 5. Only four nodes change: the leaf and the three nodes above it.

    Do not overwrite them. Make four *new* nodes. The new root points to the old left half, which did not change, and to a new right half. The new right half points to one new child and one old child. And so on.

    Now there are two roots. Starting from the old root you see the old array. Starting from the new root you see the new one. Eleven nodes are shared by both.

    A structure that keeps all its versions readable is called **persistent**. A million changes cost about 20 million small nodes, not a million copies of the array. Nothing old is ever changed, and that is what makes sharing safe.
    """,
    build="""
    A well-known use: the k-th smallest number in a part of an array. Array: 5, 2, 9, 2, 7.

    Version i is a tree over the *values*. It counts how often each value occurs among the first i numbers. Version i + 1 is version i with one count increased.

    The numbers at positions l … r − 1 are the first r without the first l. So their counts are version r minus version l, node by node.

    To find the 3rd smallest of the positions 1 to 4 (2, 9, 2, 7), walk down both versions at once. The sorted different values are 2, 5, 7, 9.

    | node covers | count in version 5 | count in version 1 | difference left | decision |
    |---|---|---|---|---|
    | 2 5 7 9 | left half: 3 | left half: 1 | 2 | 3 > 2: go right, look for number 1 there |
    | 7 9 | left half: 1 | left half: 0 | 1 | 1 ≤ 1: go left |
    | 7 | – | – | – | answer 7 |

    1. Replace the values by their ranks.
    2. Create version 0, a tree with all counts 0. One empty node that points to itself is enough.
    3. For each number, `insert(root, rank)` returns the root of the next version.
    4. For a question, walk down with the roots of version r and version l.

    **Invariant:** at every step the wanted number is the k-th smallest among those that both nodes together describe.
    """,
    reason="""
    **Correct:** nodes are never modified after creation. So a node reachable from an old root shows what it showed when that root was made. In a new version, the nodes on the changed path are fresh, and every other child pointer leads to an unchanged subtree.

    **Subtraction works** because the first l numbers are contained in the first r numbers, and counts add up. For every value range: count in positions l … r − 1 = count in version r − count in version l. A maximum could not be subtracted like this.

    **Cost:** each version adds about log₂ n + 1 nodes. For 10⁵ numbers this is about 1.8 million nodes. A question walks down one path: O(log n).

    **Compare with offline methods.** If all questions are known in advance, sorting them and using one Fenwick tree may be enough. Persistence answers *immediately*, also when a question depends on the previous answer, and it allows versions that branch like a tree.

    **Fat alternative:** store the whole array for each version. 10⁵ versions of 10⁵ numbers are 10¹⁰ entries.

    **The typical fault:** changing a shared node. One innocent `count[node] += 1` on an old node changes the past for all versions that share it.

    **Languages:** store the nodes in three parallel lists and use indices. In C++ reserve the memory first. In Rust an index into a `Vec` avoids reference-counted pointers; `Rc` works too, but is slower. In Python a tuple (count, left, right) is naturally unchangeable.
    """,
    code="""
    numbers = [5, 2, 9, 2, 7]
    values = sorted(set(numbers))
    rank = {x: i for i, x in enumerate(values)}
    count, left, right = [0], [0], [0]        # node 0 is the empty tree, its children are itself

    def insert(node, lo, hi, place):
        new = len(count)
        count.append(count[node] + 1)
        left.append(left[node])
        right.append(right[node])
        if lo < hi:
            mid = (lo + hi) // 2
            if place <= mid:
                left[new] = insert(left[node], lo, mid, place)
            else:
                right[new] = insert(right[node], mid + 1, hi, place)
        return new

    roots = [0]
    for x in numbers:
        roots.append(insert(roots[-1], 0, len(values) - 1, rank[x]))

    def kth_smallest(l, r, k):
        # k-th smallest of numbers[l:r], k starts at 1
        old, new, lo, hi = roots[l], roots[r], 0, len(values) - 1
        while lo < hi:
            here = count[left[new]] - count[left[old]]
            mid = (lo + hi) // 2
            if k <= here:
                old, new, hi = left[old], left[new], mid
            else:
                old, new, lo, k = right[old], right[new], mid + 1, k - here
        return values[lo]

    print("sorted part:", [kth_smallest(1, 5, k) for k in range(1, 5)])
    print("first three:", [kth_smallest(0, 3, k) for k in range(1, 4)])
    print("versions:", len(roots), " nodes:", len(count))
    """,
    lines={
        4: "The children of the empty node are the empty node. So an empty tree of any size needs one node, and walking down in it is safe.",
        8: "A new node with the changed count. The old node keeps its number.",
        9: "At first the copy shares both children with the old node.",
        14: "Only the child on the way to the changed place is replaced. The other pointer still leads into the old version.",
        21: "Each version starts from the one before. All roots are kept.",
        27: "Numbers of the part that fall into the left half of the value range. Both versions are read, neither is changed.",
        32: "The wanted number is in the right half. Skip the ones on the left.",
    },
    predict=("Every insertion creates one node per level. There are 4 different values. How many nodes exist at the end?",
             "1 empty node + 5 insertions · 3 levels = 16."),
    blanks=[(14, "insert(left[node], lo, mid, place)", "Which part of the old version has to be copied further down?"), (27, "count[left[new]] - count[left[old]]", "How many numbers of the part lie in the left half?"),
            (32, "k - here", "How many smaller numbers were skipped?")],
    mistake=("""
    numbers = [5, 2, 9, 2, 7]
    values = sorted(set(numbers))
    size = 4
    count = [0] * (2 * size)
    roots = [count]
    for x in numbers:
        version = roots[-1]                   # the same list again, not a new version
        i = size + values.index(x)
        while i:
            version[i] += 1
            i //= 2
        roots.append(version)

    def kth_smallest(l, r, k):
        old, new, i = roots[l], roots[r], 1
        while i < size:
            here = new[2 * i] - old[2 * i]
            i = 2 * i if k <= here else 2 * i + 1
            k -= 0 if i % 2 == 0 else here
        return values[i - size]

    print("sorted part:", [kth_smallest(1, 5, k) for k in range(1, 5)])
    print("first three:", [kth_smallest(0, 3, k) for k in range(1, 4)])
    print("versions:", len(roots), " nodes:", len(count))
    """, "Every answer is 9. All “versions” are the same list, so the difference between any two of them is 0 everywhere.",
             "Create new nodes on the changed path. Never write into a node that an older version can reach."),
    checks=[
        ("A persistent segment tree over 2¹⁷ positions receives 1000 point changes. How many new nodes are created?", ["1000", "18,000", "131,072,000"], 1,
         "Each change copies one node per level: 17 + 1 = 18."),
        ("Why can the k-th smallest of a part be found from two versions, but not the maximum of a part from two “maximum so far” versions?",
         ["Maxima need more memory", "Counts can be subtracted, maxima cannot", "Maxima are not integers"], 1,
         "If the largest number lies before the part, both versions show it, and nothing reveals the maximum of the part."),
        ("Version 7 is changed twice, giving versions 8 and 9, both based on 7. Is that a problem?", ["Yes, 8 is lost", "No, both share nodes with 7", "Only for sums"], 1,
         "Neither change writes into nodes of version 7. The versions form a tree."),
    ],
    exit="B09-E03",
    card=("How do you change a tree and keep the old version, and what does it cost?",
          "Copy the nodes on the path from the root to the change and share all others. That is O(log n) new nodes per change."),
    glossary={"persistent": "all earlier versions stay readable after a change"},
    prereqs=["B07-L04", "B07-L05"],
)

lesson(
    id="B09-L04", title="When the best cut only moves right", skill="divide-conquer-dp", minutes=36,
    objective="Speed up a partition DP from O(k·n²) to O(k·n log n) by proving that the best last cut moves monotonically and searching it by divide and conquer.",
    retrieve=("You split n items into k consecutive groups. What is the plain DP and its cost?",
              "best[j][i] = min over m < i of best[j − 1][m] + cost(m, i). With O(1) cost it takes O(k·n²)."),
    first="""
    Six parcels in a fixed order: 3, 1, 4, 1, 5 and 9 kg. They go into three vans, each van gets consecutive parcels. The strain on a van is the *square* of its load, and the total strain should be small.

    Try it with two vans first. For the first four parcels alone, the last van best starts with the third parcel. For all six it best starts with the fifth. The start never moves back when parcels are added at the end.

    That is plausible. With more parcels at the end, the last van gets heavier, so it wants to give away parcels at its front.

    If the best cut never moves to the left, you can save work. Find the best cut for the middle parcel first. For all parcels on its left, search only up to that cut. For all on its right, search only from it. Then repeat inside both halves.
    """,
    build="""
    `prev[m]` is the best strain for the first m parcels with one van fewer. `cost(m, i)` is the square of the load of parcels m … i − 1. Let `cut(i)` be the smallest m that minimises prev[m] + cost(m, i).

    solve(lo, hi, from, to): compute the row for all i in lo … hi, knowing that their cuts lie in from … to.

    1. If lo > hi, stop.
    2. mid = (lo + hi) div 2. Try every m from `from` to min(to, mid − 1). Store the best value and the cut c.
    3. solve(lo, mid − 1, from, c) and solve(mid + 1, hi, c, to).

    For the second van and prefix sums 0, 3, 4, 8, 9, 14, 23, the row with one van is 9, 16, 64, 81, 196, 529 for i = 1 … 6:

    | call | mid | cuts tried | best | cut |
    |---|---|---|---|---|
    | solve(1, 6, 0, 5) | 3 | 1, 2 | 32 | 2 |
    | solve(1, 2, 0, 2) | 1 | none is possible | – | – |
    | solve(2, 2, 0, 2) | 2 | 1 | 10 | 1 |
    | solve(4, 6, 2, 5) | 5 | 2, 3, 4 | 100 | 3 |
    | solve(4, 4, 2, 3) | 4 | 2, 3 | 41 | 2 |
    | solve(6, 6, 3, 5) | 6 | 3, 4, 5 | 277 | 4 (5 is equally good) |

    The cut 0 would leave the first van empty and is skipped here.

    **Invariant:** for every i in lo … hi, some best cut lies between `from` and `to`.
    """,
    reason="""
    **When is the cut monotone?** It is enough that for all a ≤ b ≤ c ≤ d

    cost(a, c) + cost(b, d) ≤ cost(a, d) + cost(b, c).

    In words: two overlapping groups are not worse than one group nested in the other. This is the **quadrangle inequality**.

    **It gives monotone cuts:** let b be the best cut for c and take an earlier cut a < b and a later end d > c. For the end c, b was at least as good: prev[b] + cost(b, c) ≤ prev[a] + cost(a, c). Add the inequality above. Then prev[b] + cost(b, d) ≤ prev[a] + cost(a, d). So a does not beat b for the later end d either.

    **For squares of loads:** let x, y and z ≥ 0 be the loads of a…b, b…c and c…d. Then (x + y)² + (y + z)² ≤ (x + y + z)² + y², because the difference is 2xz. It needs x·z ≥ 0. With negative weights it can fail, and then the method silently gives wrong answers.

    **Cost:** on each level of the recursion the search ranges overlap only at their ends. Together they have at most n + 2ˡᵉᵛᵉˡ cuts. With log₂ n levels one row costs O(n log n), and k rows O(k·n log n). For n = 10⁵ and k = 20 that is about 3·10⁷ instead of 10¹¹.

    **Alternatives:** for squares of sums, the lines of the convex hull trick give O(k·n). Divide and conquer needs less structure. It also works when the cost has no formula and is maintained by moving two pointers.

    **How to test the assumption:** compute all cuts with the slow DP for small random inputs and check that they never decrease. A test is no proof, but it finds wrong hopes quickly.

    **Languages:** the recursion is only log₂ n deep, so it is safe everywhere. Squares of sums need 64 bits.
    """,
    code="""
    weights = [3, 1, 4, 1, 5, 9]
    vans = 3
    n = len(weights)
    load = [0]
    for w in weights:
        load.append(load[-1] + w)
    INF = float("inf")
    tried = 0

    def next_row(prev):
        row, cut = [INF] * (n + 1), [0] * (n + 1)

        def solve(lo, hi, first, last):
            global tried
            if lo > hi:
                return
            mid = (lo + hi) // 2
            for m in range(first, min(last, mid - 1) + 1):
                tried += 1
                value = prev[m] + (load[mid] - load[m]) ** 2
                if value < row[mid]:
                    row[mid], cut[mid] = value, m
            best = cut[mid] if row[mid] < INF else first
            solve(lo, mid - 1, first, best)
            solve(mid + 1, hi, best, last)

        solve(1, n, 0, n - 1)
        return row, cut

    row = [0] + [INF] * n
    for van in range(1, vans + 1):
        row, cut = next_row(row)
        print(f"{van} van(s): row {row[1:]}  cuts {cut[1:]}")
    print("least strain:", row[n], " cuts tried:", tried)
    """,
    lines={
        18: "Only cuts inside the known window are tried, and the last van must get at least one parcel, so m stays below mid.",
        20: "The cost of a group comes from two prefix sums, so one trial takes constant time.",
        21: "A strict comparison keeps the smallest best cut. Either end of a tie works, but be consistent.",
        23: "If mid parcels cannot fill that many vans, there is no cut. Then keep the left border as it is.",
        24: "Everything left of mid has its cut at or before `best`.",
        25: "Everything right of mid has its cut at or after `best`. The value `best` itself belongs to both windows.",
        30: "Zero vans can only carry zero parcels. All other entries are impossible.",
    },
    predict=("With three vans, which parcels go into the last van?",
             "Only the 9 kg parcel. The loads are 8, 6 and 9, and 64 + 36 + 81 = 181."),
    blanks=[(18, "min(last, mid - 1)", "Which cut is the last one that makes sense?"), (24, "first, best", "Where can the cuts of the left half lie?"),
            (25, "best, last", "Where can the cuts of the right half lie?")],
    mistake=("""
    weights = [3, 1, 4, 1, 5, 9]
    vans = 3
    left, used, total, current = sum(weights), 0, 0, 0
    parts = []
    for i, w in enumerate(weights):
        share = left / (vans - used)
        if current and current + w > share and used < vans - 1:
            parts.append(current)
            left -= current
            used, current = used + 1, 0
        current += w
    parts.append(current)
    print("loads:", parts)
    print("least strain:", sum(p * p for p in parts))
    """, "It fills each van up to the fair share and prints 237 instead of 181: the loads are 4, 5 and 14. A cut that looks fair for one van ruins the last one.",
             "Compare all cuts that the DP allows. Use the monotone windows to do it fast, not a rule for a single van."),
    checks=[
        ("What exactly does the method need?", ["The cost is convex", "The best cut never moves left when the end moves right", "The cost has a formula with prefix sums"], 1,
         "Everything else is a way to prove this or to make a trial cheap."),
        ("The window of a call is 10 … 500 and mid has the best cut 200. Which window does the right half get?", ["10 … 200", "200 … 500", "201 … 500"], 1,
         "The cut may stay where it is, so 200 must remain in the window."),
        ("The weights may now be negative and the cost is still the square of the sum. What happens?", ["Nothing changes", "The proof fails and answers may be wrong", "The program crashes"], 1,
         "2xz can be negative. The program still runs and prints a number, which makes this fault dangerous."),
    ],
    exit="B09-E04",
    card=("Which inequality makes the best last cut monotone, and what does it say in words?",
          "cost(a,c) + cost(b,d) ≤ cost(a,d) + cost(b,c) for a ≤ b ≤ c ≤ d: overlapping groups are not worse than nested ones."),
    glossary={"quadrangle inequality": "overlapping intervals cost no more in total than nested ones"},
    prereqs=["B05-L03", "B03-L05"],
)

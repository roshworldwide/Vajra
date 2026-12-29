from authoring import lesson

lesson(
    id="B08-L01", title="One tree, every root", skill="rerooting", minutes=32,
    objective="Compute a tree answer for every possible root in linear total time by combining what lies below each node with what lies outside its subtree.",
    retrieve=("In a rooted tree DP, which nodes contribute to the value stored at v?",
              "Only v and the nodes below it. Nothing above v is included, so the value is the full answer for the root alone."),
    first="""
    Five huts: 0–1, 0–2, 2–3, 2–4. A clinic in hut 0 has walking distances 1, 1, 2 and 2. The sum is 6.

    Move the clinic from 0 to 2. Huts 2, 3 and 4 come one step closer. Huts 0 and 1 go one step further. So the new sum is 6 − 3 + 2 = 5. We did not walk the tree again. One subtraction and one addition were enough.

    That is **rerooting**: move the root across one edge and repair the answer. It needs two facts about each edge: what lies *below* it and what lies on the *other side*.

    Sums are friendly because you can subtract a part. The farthest distance is not. If the farthest hut lies in the branch you are moving into, you cannot subtract it. You need to know the best of all the *other* branches.
    """,
    build="""
    Root the tree at 0 for the moment. `down[v]` is the longest walk from v into its own subtree. `up[v]` is the longest walk from v that starts by going to its parent. The farthest distance from v is the larger of the two.

    | v | parent | size | down | up | farthest | sum of distances |
    |---|---|---|---|---|---|---|
    | 0 | – | 5 | 2 | 0 | 2 | 6 |
    | 1 | 0 | 1 | 0 | 3 | 3 | 9 |
    | 2 | 0 | 3 | 1 | 2 | 2 | 5 |
    | 3 | 2 | 1 | 0 | 3 | 3 | 8 |
    | 4 | 2 | 1 | 0 | 3 | 3 | 8 |

    1. List the nodes so that parents come before children.
    2. Go backwards through the list: fill `size` and `down` from the children.
    3. Go forwards. At v, collect the reaches of all its directions: `up[v]`, and `down[w] + 1` for each child w. Keep the best **two**.
    4. For child w, `up[w]` is 1 plus the best reach of v that does not use w. If w gave the best, take the second best.
    5. For sums: `total[w] = total[v] + n − 2·size[w]`.

    **Invariant:** when step 3 visits v, `up[v]` already covers everything outside the subtree of v.
    """,
    reason="""
    **Correct:** every walk that leaves v starts with exactly one neighbour. Going to a child is covered by `down`. Going to the parent p continues either to p's parent or to another child of p, and never back to v. Step 4 takes the best over exactly those directions. Parents come first in the list, so induction over the list finishes the proof.

    **Ties:** if two children give the same best reach, both are stored, one as best and one as second. Excluding one of them still leaves the right value.

    **Cost:** each edge is looked at a constant number of times, so O(n) time and memory. Running one BFS per root costs O(n²): 4·10¹⁰ steps for 2·10⁵ nodes.

    **When two values are not enough:** if the combination is neither a sum nor a maximum, for example a product modulo a number without inverses, build prefix and suffix combinations over the list of children. Everything except child i is then prefix(i) combined with suffix(i + 1).

    **A trap:** dividing out one child's factor modulo p fails as soon as a factor is 0. Prefix and suffix products never divide.

    **Languages:** a path of 2·10⁵ nodes breaks recursion in Python and may overflow the stack in C++ and Rust. A visiting order in a list avoids the question. Sums reach about n²/2 = 2·10¹⁰, so use `long long` or `i64`.
    """,
    code="""
    def every_root(n, paths):
        adj = [[] for _ in range(n)]
        for a, b in paths:
            adj[a].append(b)
            adj[b].append(a)
        parent, order = [-1] * n, [0]
        for v in order:
            for w in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    order.append(w)
        size, down = [1] * n, [0] * n
        for v in reversed(order[1:]):
            size[parent[v]] += size[v]
            down[parent[v]] = max(down[parent[v]], down[v] + 1)
        total, up = [sum(size) - n] * n, [0] * n
        for v in order:
            first = second = up[v]
            for w in adj[v]:
                if w != parent[v]:
                    reach = down[w] + 1
                    if reach > first:
                        first, second = reach, first
                    elif reach > second:
                        second = reach
            for w in adj[v]:
                if w != parent[v]:
                    total[w] = total[v] + n - 2 * size[w]
                    up[w] = 1 + (second if down[w] + 1 == first else first)
        return total, [max(d, u) for d, u in zip(down, up)]

    total, farthest = every_root(5, [(0, 1), (0, 2), (2, 3), (2, 4)])
    print("sum of distances:", total)
    print("farthest hut:    ", farthest)
    """,
    lines={
        7: "The list grows while we read it. Each parent is therefore placed before its children.",
        13: "Backwards means children first. The root is skipped because it has no parent.",
        16: "The depth of a node counts how many subtrees below the root contain it. So the sum of depths is the sum of all sizes except the root's, which is `sum(size) − n`.",
        18: "Going up is one more direction for v. Both variables start with it, so excluding a child can never lose it.",
        28: "The `size[w]` nodes below w come one step closer, the other `n − size[w]` go one step further.",
        29: "If w supplied the best reach, using it for `up[w]` would walk down into w and straight back.",
    },
    predict=("Attach hut 5 to hut 4. Does the farthest distance change for every hut?",
             "No. Hut 5 is at distance 2 from hut 2 and from hut 3 it is 3. Hut 0 changes from 2 to 3 and hut 1 from 3 to 4, while huts 2 and 3 keep 2 and 3."),
    blanks=[(16, "sum(size) - n", "How can subtree sizes add up to depths?"), (28, "n - 2 * size[w]", "Who comes closer, who goes further?"),
            (29, "second if down[w] + 1 == first else first", "Which reach must not go through w?")],
    mistake=("""
    def every_root(n, paths):
        adj = [[] for _ in range(n)]
        for a, b in paths:
            adj[a].append(b)
            adj[b].append(a)
        parent, order = [-1] * n, [0]
        for v in order:
            for w in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    order.append(w)
        size, down = [1] * n, [0] * n
        for v in reversed(order[1:]):
            size[parent[v]] += size[v]
            down[parent[v]] = max(down[parent[v]], down[v] + 1)
        total, up = [sum(size) - n] * n, [0] * n
        for v in order:
            first = max(up[v], down[v])
            for w in adj[v]:
                if w != parent[v]:
                    total[w] = total[v] + n - 2 * size[w]
                    up[w] = 1 + first
        return total, [max(d, u) for d, u in zip(down, up)]

    total, farthest = every_root(5, [(0, 1), (0, 2), (2, 3), (2, 4)])
    print("sum of distances:", total)
    print("farthest hut:    ", farthest)
    """, "Hut 2 is told that its farthest hut is 3 steps away. The walk goes up to 0 and comes back down through hut 2 itself. The sums are still right, which hides the fault.",
             "Keep the two best reaches at each node and give each child the best one that does not start with that child."),
    checks=[
        ("Three children of v offer reaches 5, 5 and 2, and `up[v]` is 1. What is `up[w]` for the first child?", ["6", "3", "2"], 0,
         "Best is 5 and second best is also 5, from the other child. Excluding the first child leaves 5, plus one step."),
        ("Why does the sum of distances not need a second best value?", ["Sums are always larger", "One branch's share can be subtracted exactly", "The tree has no cycles"], 1,
         "Subtraction undoes addition. Nothing undoes a maximum, so there the excluded value must be remembered."),
        ("Each node holds a factor modulo 12 and you need, for each child, the product of its siblings' factors. What works?",
         ["Divide the full product by the child's factor", "Prefix and suffix products over the children", "Keep the two largest factors"], 1,
         "Division modulo 12 fails for factors such as 0, 2 or 3. Prefix and suffix products need no division."),
    ],
    exit="B08-E01",
    card=("You know the best walk down from every node. What do you still need to answer for every root, and how do you get it?",
          "The best walk that leaves v upwards. For child w of v it is 1 + the best reach of v that avoids w, so keep v's two best reaches."),
    glossary={"rerooting": "moving the root across one edge and repairing the answer instead of recomputing it"},
    prereqs=["B07-L02", "B06-L07"],
)

lesson(
    id="B08-L02", title="Write the debt on the big box", skill="lazy-propagation", minutes=35,
    objective="Extend a segment tree so that a change to a whole range costs O(log n), by storing postponed changes and delivering them only when a query needs finer detail.",
    retrieve=("A query on a segment tree over n values splits its range into whole nodes. How many, at most?",
              "About 2·log₂ n. On each level at most two nodes are used completely and at most two are entered further."),
    first="""
    Eight water tanks hold 3, 1, 4, 1, 5, 9, 2 and 6 litres. Rain adds 10 litres to tanks 1 to 4. A segment tree stores the largest level of each block.

    The block of tanks 2–3 is hit completely. Its largest level was 4 and is now 14. We know this without looking at the two tanks. So we write two things on the block: "largest: 14" and a note, "each tank below still has to receive 10".

    The note is a **pending** change, also called a lazy tag. It is a debt. As long as nobody asks about tank 2 alone, nobody has to pay. When somebody does ask, we hand the note to both halves and clear it.

    The important point: the number written on a block is always correct for that block. Only the blocks *below* a note are out of date.
    """,
    build="""
    Operations: add x to every tank in l..r, and ask for the largest level in l..r.

    `best[node]` is the true maximum of the node, apart from notes that sit on its ancestors. `owed[node]` is the amount its descendants have not received yet.

    After adding 10 to 1..4:

    | node | tanks | best before | best after | owed |
    |---|---|---|---|---|
    | 1 | 0–7 | 9 | 15 | 0 |
    | 2 | 0–3 | 4 | 14 | 0 |
    | 5 | 2–3 | 4 | 14 | **10** |
    | 9 | 1 | 1 | 11 | 10 |
    | 12 | 4 | 5 | 15 | 10 |

    Leaves may carry a note too. They have no children, so nobody reads it.

    1. If the node lies outside the range, stop.
    2. If the node lies completely inside, update `best` and `owed`, and stop.
    3. Otherwise **push**: give the note to both children and set it to 0.
    4. Work on both children, then recompute `best` from them.

    A query does the same without step 4. It must push as well.

    **Invariant:** the true value of a node is `best[node]` plus all notes on its proper ancestors. Pushing before going down makes the notes above the current node zero.
    """,
    reason="""
    **Correct:** pushing moves an amount from a node to both children. For every descendant the sum of the notes above it stays the same, so the invariant holds. When the walk stops at a node, all ancestors were pushed, so `best[node]` is the true maximum.

    **Two questions decide whether lazy tags work.** Can I update a node's summary from the tag alone? For a maximum and +x, yes. For a sum I also need the number of elements. Can two waiting tags be merged into one? For additions, add them.

    **Order matters for mixed tags.** "Set to 5, then add 2" is a set to 7. "Add 2, then set to 5" is a set to 5. Decide which tag is older: the one already waiting on the child is always older than the one arriving from above.

    **A classic fault:** using 0 to mean "no set waiting". Then a real "set to 0" is lost. Use `None` or a separate flag.

    **Cost:** O(n) to build and O(log n) per operation, with about 2n nodes. For updates that change single positions a Fenwick tree is shorter. For range add and range sum only, two Fenwick trees are enough.

    **Languages:** in C++ the arrays are usually sized 4·n. In Rust, pass indices rather than references to children, otherwise two mutable borrows of the same tree collide. Range sums of 10⁵ values of 10⁹ need 64 bits.
    """,
    code="""
    level = [3, 1, 4, 1, 5, 9, 2, 6]
    n = len(level)
    best, owed = [0] * (4 * n), [0] * (4 * n)

    def build(node, lo, hi):
        if lo == hi:
            best[node] = level[lo]
            return
        mid = (lo + hi) // 2
        build(2 * node, lo, mid)
        build(2 * node + 1, mid + 1, hi)
        best[node] = max(best[2 * node], best[2 * node + 1])

    def push(node):
        for child in (2 * node, 2 * node + 1):
            best[child] += owed[node]
            owed[child] += owed[node]
        owed[node] = 0

    def add(node, lo, hi, l, r, x):
        if r < lo or hi < l:
            return
        if l <= lo and hi <= r:
            best[node] += x
            owed[node] += x
            return
        push(node)
        mid = (lo + hi) // 2
        add(2 * node, lo, mid, l, r, x)
        add(2 * node + 1, mid + 1, hi, l, r, x)
        best[node] = max(best[2 * node], best[2 * node + 1])

    def ask(node, lo, hi, l, r):
        if r < lo or hi < l:
            return float("-inf")
        if l <= lo and hi <= r:
            return best[node]
        push(node)
        mid = (lo + hi) // 2
        return max(ask(2 * node, lo, mid, l, r), ask(2 * node + 1, mid + 1, hi, l, r))

    build(1, 0, n - 1)
    add(1, 0, n - 1, 1, 4, 10)
    print("largest in 3..5:", ask(1, 0, n - 1, 3, 5))
    print("tank 2 alone:   ", ask(1, 0, n - 1, 2, 2))
    """,
    lines={
        16: "The child's own summary changes at once. Without this the child would carry a note but show an old maximum.",
        17: "The child's descendants have not heard of the change either, so the debt moves down one level.",
        18: "The debt is paid. Forget this and the same rain falls again at the next visit.",
        24: "The whole block rose by x, so its maximum rose by x. No child is visited.",
        27: "We are about to look at parts of this block, so the children must be up to date first.",
        31: "The children changed. The parent has to follow before anybody reads it.",
        38: "Reading also goes below the note. A query that skips this returns the level before the rain.",
    },
    predict=("After the rain you ask for tanks 0..7. How many nodes does the query look at?",
             "One. The root lies completely inside the range and its `best` is already correct, notes below it do not matter."),
    blanks=[(17, "owed[child] += owed[node]", "Who has to hear about the change next?"), (18, "owed[node] = 0", "What happens to a debt that was paid?"),
            (27, "push(node)", "What must happen before entering the children?")],
    mistake=("""
    level = [3, 1, 4, 1, 5, 9, 2, 6]
    n = len(level)
    best, owed = [0] * (4 * n), [0] * (4 * n)

    def build(node, lo, hi):
        if lo == hi:
            best[node] = level[lo]
            return
        mid = (lo + hi) // 2
        build(2 * node, lo, mid)
        build(2 * node + 1, mid + 1, hi)
        best[node] = max(best[2 * node], best[2 * node + 1])

    def push(node):
        for child in (2 * node, 2 * node + 1):
            best[child] += owed[node]
            owed[child] += owed[node]
        owed[node] = 0

    def add(node, lo, hi, l, r, x):
        if r < lo or hi < l:
            return
        if l <= lo and hi <= r:
            best[node] += x
            owed[node] += x
            return
        push(node)
        mid = (lo + hi) // 2
        add(2 * node, lo, mid, l, r, x)
        add(2 * node + 1, mid + 1, hi, l, r, x)
        best[node] = max(best[2 * node], best[2 * node + 1])

    def ask(node, lo, hi, l, r):
        if r < lo or hi < l:
            return float("-inf")
        if l <= lo and hi <= r:
            return best[node]
        mid = (lo + hi) // 2
        return max(ask(2 * node, lo, mid, l, r), ask(2 * node + 1, mid + 1, hi, l, r))

    build(1, 0, n - 1)
    add(1, 0, n - 1, 1, 4, 10)
    print("largest in 3..5:", ask(1, 0, n - 1, 3, 5))
    print("tank 2 alone:   ", ask(1, 0, n - 1, 2, 2))
    """, "The first answer is right and tank 2 alone shows 4 instead of 14. The query walked past the note on block 2–3 without delivering it.",
             "Push in every function that goes below a node, reading as well as writing."),
    checks=[
        ("A node covers 4 values and stores their *sum*. A tag of +3 arrives. What changes?", ["sum += 3", "sum += 12", "nothing until the push"], 1,
         "All four values rise by 3. The summary must be correct at once, so the length of the block is needed."),
        ("A child has a waiting “add 2”. From above arrives “set to 5”. What waits on the child afterwards?", ["set to 7", "set to 5", "add 7"], 1,
         "The tag from above is newer. A set wipes out everything that was waiting."),
        ("Which statement is true at every moment?", ["Every leaf stores its current value", "`best[node]` ignores only notes on its ancestors", "At most one note exists per operation"], 1,
         "Leaves may be out of date. The value of a node plus the notes above it is always the truth."),
    ],
    exit="B08-E02",
    card=("A range update stops at a fully covered node. Which two things do you change there, and when do its children learn about it?",
          "Its summary, so that it is correct at once, and its pending tag. The children receive the tag when some operation goes below the node."),
    glossary={"lazy tag": "a change stored on a node that its descendants have not received yet"},
    prereqs=["B07-L04"],
)

lesson(
    id="B08-L03", title="Remember the set, forget the order", skill="bitmask-dp", minutes=30,
    objective="Replace a search over all n! orders by a table over 2ⁿ sets, and decide which extra facts beside the set the future depends on.",
    retrieve=("How do you test whether element i is in the set stored in the integer `done`, and how do you add it?",
              "`done >> i & 1` tests it. `done | 1 << i` adds it."),
    first="""
    A print shop has four jobs. Switching from one job to another takes time, because colours must be washed out. The time depends on both jobs. You want the order with the least switching.

    Suppose jobs 0, 1 and 2 are finished and job 2 was the last one. Two different pasts lead here: 0, 1, 2 with cost 14, and 1, 0, 2 with cost 7. What comes next costs the same in both cases. So the past with cost 14 can be forgotten forever.

    The future needs only two facts: **which** jobs are finished and **which** one was last. The set of finished jobs fits into the bits of one integer, a **bitmask**: jobs 0, 1 and 2 are 0111 in binary, which is 7.

    With 16 jobs there are 2·10¹³ orders, but only 65,536 sets with 16 possible last jobs each.
    """,
    build="""
    `best[done][last]` is the least switching time over all orders of the jobs in `done` that end with `last`.

    1. Start with a single job: `best[1 << v][v] = 0`.
    2. Go through all sets in increasing numeric order.
    3. For each `last` in the set and each job `nxt` outside it, try `best[done][last] + switch[last][nxt]` as a value for the larger set.
    4. The answer is the smallest entry of the full set.

    A part of the table for the times in the program:

    | done | binary | last | best | order |
    |---|---|---|---|---|
    | 3 | 0011 | 1 | 6 | 0, 1 |
    | 3 | 0011 | 0 | 2 | 1, 0 |
    | 7 | 0111 | 2 | 7 | 1, 0, 2 |
    | 15 | 1111 | 3 | 8 | 1, 0, 2, 3 |

    **Why numeric order works:** adding a job only adds a bit, so the larger set is a larger integer. Each entry is final before it is read.

    **Invariant:** when the loop reaches `done`, every `best[done][·]` is the true minimum.
    """,
    reason="""
    **Correct:** take the best order for a set that ends with `nxt`. Remove `nxt`. What remains is an order of the smaller set with some last job, and it must itself be the cheapest of that kind. Otherwise swapping in a cheaper one would improve the whole. The loop tries every possible last job, so it finds the minimum.

    **Choosing the state** is the real work. Leave something out that the future needs, and the answer is wrong. Here the last job matters because the next switch depends on it. Add something the future does not need, and the table explodes. If the cost of the next step depended only on *how much time* has passed, and each job has a fixed length, then the set alone would do: the elapsed time is the sum over the set.

    **Cost:** 2ⁿ sets · n last jobs · n next jobs. For n = 16 that is about 8 million useful steps, for n = 20 about 200 million. Memory is 2ⁿ·n numbers: 20 million for n = 20, or 160 MB as 64-bit integers.

    **Subsets of subsets:** some problems split a set into two parts. Looping over all submasks of all masks costs 3ⁿ, because each element is in the part, in the rest or in neither. `sub = (sub − 1) & mask` walks through them.

    **Alternatives:** if the costs have more structure, a greedy or a matching may solve n = 1000. The general problem is NP-hard, so no polynomial method is known.

    **Languages:** in C++ and Rust use one flat array `best[done * n + last]`. In C++ `1 << 31` overflows an `int`; write `1LL << i` when i can reach 31.
    """,
    code="""
    INF = float("inf")
    switch = [
        [0, 6, 5, 9],
        [2, 0, 8, 7],
        [4, 3, 0, 1],
        [8, 9, 6, 0],
    ]
    n = len(switch)
    best = [[INF] * n for _ in range(1 << n)]
    came = [[-1] * n for _ in range(1 << n)]
    for v in range(n):
        best[1 << v][v] = 0
    for done in range(1 << n):
        for last in range(n):
            if best[done][last] == INF:
                continue
            for nxt in range(n):
                if done >> nxt & 1:
                    continue
                price = best[done][last] + switch[last][nxt]
                more = done | 1 << nxt
                if price < best[more][nxt]:
                    best[more][nxt] = price
                    came[more][nxt] = last
    done = (1 << n) - 1
    last = min(range(n), key=lambda v: best[done][v])
    print("least switching time:", best[done][last])
    order = []
    while last != -1:
        order.append(last)
        done, last = done ^ (1 << last), came[done][last]
    print("order:", order[::-1])
    """,
    lines={
        9: "One row per set, one column per last job. 16 · 4 numbers replace 24 orders; the gap grows very fast with n.",
        12: "The first job needs no switch. Every job may be the first, so all four entries are 0.",
        13: "Larger sets are larger integers, so counting upwards visits every set before its supersets.",
        15: "INF means that this state is impossible, for example a last job that is not in the set.",
        18: "Skip jobs that are already finished.",
        24: "Remember which job came before. The table of costs alone does not tell you the order.",
        31: "The right side is evaluated first, so `came[done][last]` still uses the old set.",
    },
    predict=("The cheapest single switch is 2→3 with time 1. Must the best order start with job 2?",
             "No. The best order is 1, 0, 2, 3 with 2 + 5 + 1 = 8. It uses the cheap switch at the end."),
    blanks=[(13, "range(1 << n)", "Which sets, and in which order?"), (18, "done >> nxt & 1", "When is a job not allowed as the next one?"),
            (20, "best[done][last] + switch[last][nxt]", "Old cost plus which switch?")],
    mistake=("""
    INF = float("inf")
    switch = [
        [0, 6, 5, 9],
        [2, 0, 8, 7],
        [4, 3, 0, 1],
        [8, 9, 6, 0],
    ]
    n = len(switch)
    best = [INF] * (1 << n)
    order = [[] for _ in range(1 << n)]
    for v in range(n):
        best[1 << v], order[1 << v] = 0, [v]
    for done in range(1, 1 << n):
        for nxt in range(n):
            if done >> nxt & 1:
                continue
            price = best[done] + switch[order[done][-1]][nxt]
            more = done | 1 << nxt
            if price < best[more]:
                best[more], order[more] = price, order[done] + [nxt]
    print("least switching time:", best[-1])
    print("order:", order[-1])
    """, "It keeps one best order per set and reports 14 instead of 8. The cheapest way to finish {0, 1, 2} ends with job 0 and costs 5, but from there job 3 costs 9 more. The order 1, 0, 2 costs 7 and continues for 1.",
             "Add the last job to the state. The next switch depends on it, so the set alone is not enough."),
    checks=[
        ("Jobs have fixed lengths and a job finishing at time t costs w·t. There is no switching time. Which state is enough?",
         ["the set", "the set and the last job", "the full order"], 0,
         "The elapsed time is the sum of the lengths in the set. The order inside the set does not change what comes later."),
        ("How many pairs (mask, submask) exist for n = 10 elements?", ["2²⁰", "3¹⁰", "10!"], 1,
         "Each element is in the submask, only in the mask, or in neither: three choices each."),
        ("Why may the loop go through the sets in plain numeric order?", ["Small numbers are small sets", "Adding an element makes the integer larger", "The order does not matter"], 1,
         "8 is a one-element set and 7 has three elements, so size does not follow the number. Only the superset relation does."),
    ],
    exit="B08-E03",
    card=("You want the best order of 16 items. What do you store instead of the order, and what else belongs in the state?",
          "The set of used items as a bitmask, plus exactly the facts that later costs depend on, often the last item."),
    glossary={"bitmask": "an integer whose bits say which elements are in a set"},
    prereqs=["B05-L07", "B05-L03"],
)

lesson(
    id="B08-L04", title="Change your mind along a path", skill="bipartite-matching", minutes=32,
    objective="Find the largest set of disjoint pairs between two sides by searching for augmenting paths, and use a cover of equal size to prove that it is largest.",
    retrieve=("A DFS from node s marks visited nodes. How often does it look at each edge?",
              "At most once per endpoint, so a search costs O(n + m)."),
    first="""
    Three helpers and three tasks. Ana can cook or clean. Ben can only cook. Cem can clean or drive.

    Go through them in order. Ana takes cooking. Ben also needs cooking, and it is gone. Is Ben out? No. Ask Ana whether she can do something else. She can clean, and cleaning is free. So Ana moves to cleaning and Ben gets cooking. Then Cem wants cleaning, which is taken by Ana. Ana could only move back to cooking, where Ben is stuck. Cem takes driving instead. All three have a task.

    The chain Ben – cooking – Ana – cleaning is an **augmenting path**. It starts at a free helper, ends at a free task, and alternates between new pairs and old pairs. Swapping new and old along the path gives one more pair than before.
    """,
    build="""
    **Input:** for each person on the left, the tasks they can do. **Output:** the largest number of pairs in which every person and every task appears at most once. Such a set of pairs is a **matching**.

    `owner[t]` is the person who currently holds task t, or −1.

    1. For each person p, start with an empty set `seen` of tasks.
    2. `find(p)`: for each task t of p that is not in `seen`, add it to `seen`. If t is free, or if `find(owner[t])` succeeds, set `owner[t] = p` and report success.
    3. If no task works, report failure.

    | step | search | owner of cook, clean, drive |
    |---|---|---|
    | Ana | cook is free | Ana, –, – |
    | Ben | cook → Ana → clean is free | Ben, Ana, – |
    | Cem | clean → Ana → cook → Ben, stuck; drive is free | Ben, Ana, Cem |

    **Invariant:** `owner` always describes a matching. A successful search adds one pair. A person who got a task may change it later but never loses out.

    A failed person never needs a second try: later swaps cannot open a path from them.
    """,
    reason="""
    **Why no path means largest** (Berge): compare your matching M with a larger one, L. Put both on the table and remove the pairs they share. Every person and task touches at most one pair of each, so the rest falls into paths and circles that alternate between M and L. Since L has more pairs, some path has more L-pairs than M-pairs. It starts and ends at places that are free in M. That is an augmenting path for M. So if M has none, no larger L exists.

    **A certificate** (König): after the last search, take the unmatched people and everything reachable from them by alternating paths. The people *not* reached together with the tasks reached touch every possible pair, and there are exactly as many of them as pairs in M. No matching can be larger than such a **cover**. The largest number of people and tasks with no possible pair among them is then the total minus the matching.

    **Cost:** one search costs O(E), and there is one per person, so O(V·E). With 1000 people and 20,000 possible pairs that is at most 2·10⁷ steps. Hopcroft–Karp finds many shortest paths at once and needs O(E·√V).

    **Greedy fails:** giving each person the first free task can lose up to half of the pairs. Serving the person with the fewest options first helps often, but not always.

    **Two sides are essential.** In a general graph an odd circle confuses the alternation, and the much harder blossom algorithm is needed.

    **Languages:** the recursion can be as deep as the number of people. In Python write it with a stack or raise the limit on purpose for n above about 1000.
    """,
    code="""
    can = {
        "Ana": ["cook", "clean"],
        "Ben": ["cook"],
        "Cem": ["clean", "drive"],
        "Dia": ["cook", "clean"],
    }
    owner = {}

    def find(person, seen):
        for task in can[person]:
            if task in seen:
                continue
            seen.add(task)
            if task not in owner or find(owner[task], seen):
                owner[task] = person
                return True
        return False

    pairs = 0
    for person in can:
        ok = find(person, set())
        pairs += ok
        print(f"{person}: {'placed' if ok else 'no task'}  {owner}")
    print("largest number of pairs:", pairs)
    """,
    lines={
        7: "A task is a key only while somebody holds it. The dictionary is the whole matching.",
        11: "A task that was tried in this search failed or is in use on the current path. Trying it again could loop forever.",
        14: "Either the task is free, or its owner can find another one. The order of the two tests matters: a free task has no owner to ask.",
        15: "The change happens on the way back, when the end of the path is known to be free. A failed search leaves everything as it was.",
        21: "Each person starts with a fresh `seen`. With one shared set, tasks used earlier would look forbidden.",
    },
    predict=("Dia can cook or clean, and both are taken. Will the program place her?",
             "No. Cook, clean and their owners Ana and Ben form a closed circle: three people share two tasks. That is also the proof."),
    blanks=[(14, "task not in owner or find(owner[task], seen)", "When can this person get the task?"), (15, "owner[task] = person", "What changes once a free end was found?"),
            (21, "set()", "What must be new for each person?")],
    mistake=("""
    can = {
        "Ana": ["cook", "clean"],
        "Ben": ["cook"],
        "Cem": ["clean", "drive"],
        "Dia": ["cook", "clean"],
    }
    owner = {}
    pairs = 0
    for person in can:
        ok = False
        for task in can[person]:
            if task not in owner:
                owner[task] = person
                ok = True
                break
        pairs += ok
        print(f"{person}: {'placed' if ok else 'no task'}  {owner}")
    print("largest number of pairs:", pairs)
    """, "Ben gets no task, and the program reports 2 pairs. Nobody ever asks Ana to move from cooking to cleaning.",
             "When a task is taken, search for another task for its owner before giving up."),
    checks=[
        ("An augmenting path uses 4 new pairs. How many old pairs does it give up?", ["3", "4", "5"], 0,
         "It starts and ends with a new pair and alternates, so there is one old pair fewer. The gain is exactly one."),
        ("In a graph with 10 people and 8 tasks the largest matching has 6 pairs. How large is the largest group of people and tasks with no possible pair inside it?",
         ["6", "12", "18"], 1, "Remove a smallest cover, which has 6 members by König. The other 18 − 6 = 12 have no possible pair among them."),
        ("The search for Ben fails. Later Cem is placed. Should Ben be tried again?", ["Yes", "No", "Only if Cem took a task Ben can do"], 1,
         "If augmenting for Cem created a path from Ben, then combining the two paths would give a path from Ben before, which contradicts the failure."),
    ],
    exit="B08-E04",
    card=("When is a bipartite matching as large as possible, and how do you check it?",
          "Exactly when no alternating path joins a free left node to a free right node. Search for one from each left node."),
    glossary={"matching": "a set of pairs in which nobody appears twice", "augmenting path": "an alternating path from a free node on one side to a free node on the other"},
    prereqs=["B05-L02"],
)

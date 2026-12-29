from authoring import lesson

lesson(
    id="B12-L01", title="A forest that changes while you ask", skill="dynamic-forests", minutes=55,
    objective="Keep a forest under adding and removing edges, and answer questions about any route in O(log n) amortized time.",
    retrieve=("Heavy-light decomposition answers route questions quickly. What must stay fixed for it to work?",
              "The tree itself. The chains are computed once from the subtree sizes. A single moved edge can change many chains."),
    first="""
    Five huts in a chain: 1–2–3–4–5, with loads 4, 9, 2, 7, 1. The largest load between 1 and 5 is 9. Now cable 2–3 is taken away and cable 1–5 is added. The route from 2 to 3 has become 2–1–5–4–3. Its largest load is still 9, but the order of the huts has changed, and part of the chain is walked backwards.

    A fixed decomposition would have to be rebuilt. Instead we store routes in search trees that can be **cut**, **joined** and **turned round**. Each search tree holds one vertical chain of huts, sorted by depth. The keys are never written down. The position in the tree *is* the depth.

    The new idea is that nobody chooses the chains in advance. Whatever you asked about last becomes one chain. That sounds careless, but it is what makes the total cost small.
    """,
    build="""
    Root each tree of the forest somewhere. Every node marks at most one child edge as **preferred**. Preferred edges form chains. Each chain is a splay tree ordered by depth. The top of a splay tree stores a one-way pointer to the node above the chain. That node does not know about it.

    `access(x)` makes the route from the root to x one single chain. On the chain 1–2–3–4 with the preferred chains {1, 2} and {3, 4}, `access(3)` does this:

    | step | y | action | chains afterwards |
    |---|---|---|---|
    | 1 | 3 | splay 3, drop its deeper part | {1, 2}, {3}, {4} |
    | 2 | 2 | splay 2, hang {3} below it | {1, 2, 3}, {4} |
    | 3 | – | splay 3 to the top | {1, 2, 3}, {4} |

    **Invariant:** reading a splay tree from left to right gives one chain from its shallowest to its deepest node.

    1. *make_root(x):* access(x), then set a flag that reverses the chain. x is now the shallowest node.
    2. *link(a, b):* make_root(a), then let a point up to b.
    3. *route(a, b):* make_root(a), access(b). The splay tree of b is the route. Read its stored total.
    4. *cut(a, b):* make_root(a), access(b). Now a is the left child of b. Clear both pointers.

    A flag is pushed down before anyone looks at the children. A stored total is recomputed whenever a child changes.
    """,
    reason="""
    **Correct:** a rotation changes the shape of a splay tree but not the order from left to right. Access only cuts below y and hangs a deeper chain there, so the order stays the depth. The reversal turns the top chain upside down, which is exactly what a new root does. All other chains keep their direction.

    **Cost:** one access can take n steps. In total, q operations take O((n + q) log n). The reason is a potential function: the sum of log(size) over all nodes, where the size counts everything below a node, including hanging chains. A long access makes deep nodes shallow and lowers the sum by almost as much as it cost. E01 gives the full argument.

    **Edge case:** asking for the route between unconnected nodes. After make_root(a) and access(b), a has a pointer upwards only if it lies on the route to b.

    **Alternatives:** if all events are known in advance, an offline method with a union structure and undo is shorter and often faster. Euler tour trees handle subtree totals easily but not route maxima.

    **Languages:** Python spends about 100 microseconds per operation. C++ and Rust need about one. In Rust, store indices in vectors. Linked nodes with references would fight the borrow checker, because every node is reachable from two sides.
    """,
    code=r"""
    load = [0, 4, 9, 2, 7, 1]
    best, up, kid, flip = load[:], [0] * 6, [[0, 0] for _ in load], [False] * 6
    def top(x): return up[x] == 0 or x not in kid[up[x]]
    def pull(x): best[x] = max(load[x], best[kid[x][0]], best[kid[x][1]])
    def push(x):
        if flip[x]:
            kid[x].reverse()
            flip[x] = False
            for c in kid[x]: flip[c] = not flip[c]
    def rotate(x):
        p = up[x]
        g, d = up[p], kid[p].index(x)
        if not top(p): kid[g][kid[g].index(p)] = x
        b = kid[x][1 - d]
        kid[p][d], kid[x][1 - d] = b, p
        up[b], up[p], up[x] = p if b else 0, x, g
        pull(p); pull(x)
    def splay(x):
        chain = [x]
        while not top(chain[-1]): chain.append(up[chain[-1]])
        while chain: push(chain.pop())
        while not top(x):
            p = up[x]
            if not top(p):
                rotate(p if kid[up[p]].index(p) == kid[p].index(x) else x)
            rotate(x)
    def access(x):
        last, y = 0, x
        while y:
            splay(y)
            kid[y][1] = last
            pull(y)
            last, y = y, up[y]
        splay(x)
    def expose(a, b):                    # b's splay tree becomes the route a .. b
        access(a); flip[a] = not flip[a]; access(b)
        return a == b or up[a] != 0
    for a in range(1, 5):
        expose(a, a); up[a] = a + 1      # lay cable a - (a + 1)
    expose(1, 4); print("largest load 1..4:", best[4])
    expose(2, 3); kid[3][0] = up[2] = 0; pull(3)
    print("2 and 3 connected:", expose(2, 3))
    expose(1, 1); up[1] = 5
    expose(1, 4); print("largest load 1..4:", best[4])
    """,
    lines={
        3: "A splay top has a pointer up, but the node above does not list it as a child. This one test separates the two kinds of links.",
        9: "The flag moves to both children. Reversing the whole chain at once would cost its full length.",
        17: "First p, then x: p is now below x, so its value must be ready before x is computed.",
        21: "Push from the top downwards before the first rotation. Otherwise left and right may still be exchanged in secret.",
        31: "The deeper part of y is replaced by the chain we came from. The old deeper part keeps its pointer up and becomes a chain of its own.",
        36: "Access a, reverse, access b. Afterwards the splay tree of b holds exactly the route, with a at its left end.",
        41: "Cutting: a is the left child of b. Remove the pointer in both directions, then refresh b.",
    },
    predict=("After the changes the chain is 2–1–5–4–3 with the loads 9, 4, 1, 7, 2. What is the largest load from 1 to 4?",
             "7. The route is 1–5–4 with the loads 4, 1 and 7. Hut 2 with load 9 is not on it."),
    blanks=[(9, "not flip[c]", "What happens to a flag when two reversals meet?"), (31, "kid[y][1] = last", "Which part of the chain is replaced?"),
            (37, "up[a] != 0", "When is a on the route to b?")],
    mistake=(r"""
    # the same question on a decomposition that was computed once and never updated
    load = [0, 4, 9, 2, 7, 1]
    place = {hut: i for i, hut in enumerate([1, 2, 3, 4, 5])}

    def largest(a, b):
        i, j = sorted((place[a], place[b]))
        return max(load[i + 1:j + 2])

    print("largest load 1..4:", largest(1, 4))
    print("2 and 3 connected:", True)
    print("largest load 1..4:", largest(1, 4))
    """, "After the change it still answers 9 for the route from 1 to 4. The old order 1, 2, 3, 4, 5 is used, although hut 2 is no longer between them.",
             "Any order that is fixed in advance describes only the first forest. Store the chains in search trees that can be cut and joined, and let each question rearrange them."),
    checks=[
        ("What is the root of a splay tree in this structure?", ["The root of the forest tree", "Some node of the chain, usually the one splayed last", "The deepest node of the chain"], 1,
         "The splay tree is ordered by depth. Its root is just the node on top now. The shallowest node of the chain is the leftmost one."),
        ("After `access(x)`, which nodes are in the splay tree of x?", ["The whole subtree of x", "Exactly the nodes from the tree root to x", "All neighbours of x"], 1,
         "Everything deeper than x was cut off, and all chains above were joined."),
        ("Why must flags be pushed before a rotation?", ["To save memory", "Because left and right may still be exchanged below a flag", "Because the maximum changes"], 1,
         "A flag says that the children should be swapped. A rotation that ignores this moves the wrong subtree. The maximum does not depend on the order."),
    ],
    exit="B12-E01", prereqs=["B09-L01", "B10-L06"],
    card=("How do you read the largest value on the route a–b in a changing forest?",
          "make_root(a), access(b), then read the value stored at b: its splay tree is exactly the route."),
    glossary={"preferred child": "the one child edge of a node that belongs to the same chain", "splay": "move a node to the top of its search tree by rotations in pairs",
              "amortized": "averaged over a whole sequence of operations, in the worst case"},
)

lesson(
    id="B12-L02", title="Pay a fee until the count is right", skill="lagrangian-dp", minutes=45,
    objective="Replace *exactly k pieces* by a fee per piece, prove that the replacement is allowed, and recover the exact answer even when several counts tie.",
    retrieve=("A DP cuts a row of n numbers into exactly k groups. How many states does the direct version have?",
              "n · k: the position and the number of groups used so far. For n = k = 10⁵ that is 10¹⁰."),
    first="""
    Cut the row 1 1 1 1 into groups. A group with sum s costs s². With one group the cost is 16. With two groups it is 4 + 4 = 8. With three it is 4 + 1 + 1 = 6, and with four it is 4.

    Now nobody tells you how many groups to make, but each group costs a fee. Fee 0: four groups are best. Fee 10: compare 16 + 10, 8 + 20, 6 + 30, 4 + 40. One group is best. Fee 5: 21, 18, 21, 24. Two groups are best. By turning the fee you steer the number of groups, although the DP never counts them as part of its state.

    There is one trap in this tiny example. With fee 2 the totals are 18, 12, 12, 12. Two, three and four groups tie. No fee makes three groups the *only* best choice.
    """,
    build="""
    Let f(k) be the lowest cost with exactly k groups. Here f = 16, 8, 6, 4. The savings are 8, 2, 2. They never increase. A function with this property is called **convex**.

    For a fee t define C(t) = min over k of f(k) + t·k. A DP over positions only computes it: `best[j] = min over i of best[i] + cost(i, j) + t`.

    | fee t | f(1)+t | f(2)+2t | f(3)+3t | f(4)+4t | best counts |
    |---|---|---|---|---|---|
    | 9 | 25 | 26 | 33 | 40 | 1 |
    | 8 | 24 | 24 | 30 | 36 | 1, 2 |
    | 3 | 19 | 14 | 15 | 16 | 2 |
    | 2 | 18 | 12 | 12 | 12 | 2, 3, 4 |
    | 1 | 17 | 10 | 9 | 8 | 4 |

    **Key fact:** if f is convex and whole-numbered, then for each k there is a whole fee t at which k is among the best counts.

    1. Write a DP that returns C(t) and the *smallest* number of groups that reaches it.
    2. This number does not grow when t grows. Find the smallest t for which it is at most k.
    3. Print C(t) − t·k.

    Step 3 uses the k from the task, not the count from the DP. For k = 3 the DP reports t = 2 and two groups. The answer is 12 − 2·3 = 6.
    """,
    reason="""
    **Why f is convex here.** Let c(a, b) be the cost of a group from border a to border b. Squares satisfy c(a, c) + c(b, d) ≤ c(a, d) + c(b, c) for a ≤ b ≤ c ≤ d. Take a best plan with k−1 groups and one with k+1 groups. The second has two groups more, so somewhere one of its groups lies inside a group of the first, with exactly one more group of the second plan before it. Exchange everything after this place. Both new plans have k groups, and by the inequality the total cost did not rise. So 2·f(k) ≤ f(k−1) + f(k+1).

    **Why whole fees are enough.** The best counts for fee t are those where the saving before is ≥ t and the saving after is ≤ t. All savings are whole numbers, so t = *saving before k* works.

    **Cost.** One DP pass times log₂ of the largest saving. With an O(n) or O(n log n) pass this replaces O(n·k). The simple pass below is O(n²).

    **When it fails:** if the savings are not monotone, some k is never best for any fee. Example: f = 0, 100, 0. The method then returns a number that no plan has. E12 shows a natural task where this happens. Test the savings on small cases before you trust the trick.

    **Languages:** the fee can be as large as f(1). In C++ and Rust check that C(t) with n fees still fits 64 bits.
    """,
    code=r"""
    row = [1, 1, 1, 1, 6, 2]
    total = [0]
    for x in row:
        total.append(total[-1] + x)
    n = len(row)

    def with_fee(t):
        best = [(0, 0)]                        # (cost including fees, groups)
        for j in range(1, n + 1):
            best.append(min((best[i][0] + (total[j] - total[i]) ** 2 + t, best[i][1] + 1) for i in range(j)))
        return best[n]

    def exactly(k):
        low, high = 0, total[n] ** 2 + 1
        while low < high:
            t = (low + high) // 2
            if with_fee(t)[1] <= k:
                high = t
            else:
                low = t + 1
        cost, groups = with_fee(low)
        print(f"k={k}: fee {low}, the DP used {groups} groups, answer {cost - low * k}")

    for k in range(1, n + 1):
        exactly(k)
    """,
    lines={
        8: "Each entry is a pair. Python compares the cost first and the number of groups second, so ties choose fewer groups.",
        10: "The state is only the position. The number of groups is carried along but never restricts a choice.",
        14: "A fee above the cost of a single group makes one group best, so the search range contains the right fee.",
        17: "With *fewest groups on ties*, the smallest fee that satisfies this has k among its best counts.",
        22: "Give back exactly k fees. The number of groups found by the DP can differ from k.",
    },
    predict=("For which k does the DP use a different number of groups than k?",
             "Only for k = 5. The savings are 64, 24, 8, 2, 2, so at fee 2 the counts 4, 5 and 6 tie, and the DP shows the smallest. The answer 46 is still exact, because 5 fees are given back."),
    blanks=[(10, "+ t", "What does a new group cost besides its square?"), (17, "<= k", "Which counts allow a smaller fee?"), (22, "cost - low * k", "How many fees must be given back?")],
    mistake=(r"""
    row = [1, 1, 1, 1, 6, 2]
    total = [0]
    for x in row:
        total.append(total[-1] + x)
    n = len(row)

    def with_fee(t):
        best = [(0, 0)]
        for j in range(1, n + 1):
            best.append(min((best[i][0] + (total[j] - total[i]) ** 2 + t, best[i][1] + 1) for i in range(j)))
        return best[n]

    def exactly(k):
        low, high = 0, total[n] ** 2 + 1
        while low < high:
            t = (low + high) // 2
            if with_fee(t)[1] <= k:
                high = t
            else:
                low = t + 1
        cost, groups = with_fee(low)
        print(f"k={k}: fee {low}, the DP used {groups} groups, answer {cost - low * groups}")

    for k in range(1, n + 1):
        exactly(k)
    """, "For k = 5 it prints 48, the same as for k = 4. At fee 2 the counts 4, 5 and 6 tie, and the program returns the cost for the count it happened to find.",
             "Subtract `low * k`. All tied counts have the same cost including fees, so the formula is right for each of them."),
    checks=[
        ("f(1), f(2), f(3) = 10, 9, 5. Can a fee find f(2)?", ["Yes, with fee 1", "Yes, with fee 4", "No, 2 groups are never best"], 2,
         "The savings are 1 and 4, so they increase. For 2 to be best the fee must be ≤ 1 and ≥ 4 at the same time."),
        ("Why does the count from the DP not decide the final answer?", ["It is wrong", "Several counts can share the best cost, and the DP shows only one", "It is too slow to compute"], 1,
         "The count is correct for some best plan. The task asks for k, which can be another count with the same total."),
        ("What must you prove before you use the method?", ["That f is convex or concave in k", "That all costs are positive", "That the DP is linear"], 0,
         "Without this property some k is not best for any fee."),
    ],
    exit="B12-E02", transfer="B12-E21", prereqs=["B10-L05", "B05-L06"],
    card=("After the search with a fee per piece, how do you get the answer for exactly k pieces?",
          "C(t) − t·k, with the k of the task. Prove first that the gains f(k+1) − f(k) are monotone."),
    glossary={"convex": "the steps f(k+1) − f(k) never decrease; for costs, the savings never increase", "relaxed problem": "a version in which a hard limit is replaced by a price"},
)

lesson(
    id="B12-L03", title="Sums over all subsets at once", skill="subset-convolution", minutes=45,
    objective="Compute the sum over all subsets of every set in O(2ⁿ·n), undo it, and combine two functions over disjoint pairs of sets.",
    retrieve=("How many pairs (S, T) with T ⊆ S exist for n elements?",
              "3ⁿ. Each element is outside S, in S but not in T, or in both."),
    first="""
    Two switches, 0 and 1. The four sets are {}, {0}, {1} and {0, 1}, written as 0, 1, 2 and 3. They carry the values 5, 1, 2 and 7. For each set we want the total over all sets inside it.

    For {0, 1} that is 5 + 1 + 2 + 7 = 15. For {0} it is 5 + 1 = 6.

    Do it switch by switch. First switch 0: every set that contains it adds the value of the same set without it. This gives 5, 6, 2, 9. Then switch 1 in the same way: 5, 6, 7, 15. Finished, with two additions per switch and no subset listed.

    The order matters. If you handle set 3 completely, with both switches, before you go on, it adds 6 and then 7. The value 5 of the empty set is then counted twice.
    """,
    build="""
    **Forward:** for each bit b, for each S that contains b: `a[S] += a[S without b]`.

    | after | {} | {0} | {1} | {0,1} |
    |---|---|---|---|---|
    | start | 5 | 1 | 2 | 7 |
    | bit 0 | 5 | 6 | 2 | 9 |
    | bit 1 | 5 | 6 | 7 | 15 |

    **Invariant:** after bit b, `a[S]` is the sum over all T ⊆ S that agree with S on every bit above b.

    **Backward:** the same loops with minus. They undo the forward pass exactly.

    **Pairs with a union.** Transform f and g, multiply entry by entry, transform back. The product at S counts pairs (A, B) with A ⊆ S and B ⊆ S, which is the same as A ∪ B ⊆ S. The backward pass leaves the pairs with A ∪ B = S.

    **Pairs without overlap.** Often A and B must also be disjoint. Two sets with union S are disjoint exactly when |A| + |B| = |S|. So keep the sizes apart:

    1. Split f into layers F₀ … Fₙ, where F_i holds only the sets of size i. Do the same for g.
    2. Transform every layer.
    3. For each S and each total t: H_t[S] = Σ F_i[S] · G_{t−i}[S].
    4. Transform every H_t back. The answer at S is H_{|S|}[S]. Ignore the other entries.
    """,
    reason="""
    **Correct (forward):** when bit b is handled, the sets T that contain b are already in a[S], and those that do not are in a[S without b]. The two groups do not overlap. That is the step of the invariant.

    **Correct (disjoint pairs):** |A| + |B| = |A ∪ B| + |A ∩ B|. At S with |S| = t, a pair with union S and total size t has an empty overlap.

    **Cost:** 2ⁿ·n for one transformation. The disjoint version needs n + 1 of them per function and n² products per set: O(2ⁿ·n²). For n = 20 that is about 4·10⁸ simple steps against 3²⁰ ≈ 3.5·10⁹.

    **Counterexample for a shortcut:** f = g = 1 on {0} and 0 elsewhere. The union product gives 1 at {0}, but no disjoint pair has union {0} there. Without the layers the answer is wrong.

    **Alternative:** listing the subsets of each S with `T = (T − 1) & S` costs 3ⁿ. It is shorter, has a small constant and is the better choice up to about n = 16 in C++.

    **Languages:** intermediate entries of the layers can be nonzero garbage for |S| ≠ t. In C++ and Rust they can also overflow, so reduce modulo p in every step. In C++ use unsigned 64-bit products. In Python `%` always returns a value from 0 to p − 1, in C++ and Rust it can be negative after a subtraction.
    """,
    code=r"""
    n = 3
    size = 1 << n
    ones = [bin(s).count("1") for s in range(size)]

    def forward(a):
        for b in range(n):
            for s in range(size):
                if s >> b & 1:
                    a[s] += a[s ^ (1 << b)]
        return a

    def backward(a):
        for b in range(n):
            for s in range(size):
                if s >> b & 1:
                    a[s] -= a[s ^ (1 << b)]
        return a

    def disjoint(f, g):
        F = [forward([f[s] * (ones[s] == i) for s in range(size)]) for i in range(n + 1)]
        G = [forward([g[s] * (ones[s] == i) for s in range(size)]) for i in range(n + 1)]
        out = [0] * size
        for t in range(n + 1):
            H = backward([sum(F[i][s] * G[t - i][s] for i in range(t + 1)) for s in range(size)])
            for s in range(size):
                if ones[s] == t:
                    out[s] = H[s]
        return out

    f = [1, 2, 0, 1, 3, 0, 1, 1]
    print("subset sums:", forward(f[:]))
    print("and back:   ", backward(forward(f[:])))
    print("splits:     ", disjoint(f, [1] * size))
    """,
    lines={
        6: "One bit at a time, for all sets. The loop over the bits must be the outer one.",
        9: "`s` contains bit b, and `s ^ (1 << b)` is the same set without it. This entry does not change during the round for b.",
        20: "Layer i keeps only the sets of size i. The sizes survive the transformation because the layers never mix.",
        24: "Sizes that add up to t. The product at s combines all pairs that lie inside s.",
        26: "Only here is the entry the number we want. For other sets it mixes pairs that overlap.",
    },
    predict=("g is 1 everywhere, so `splits` at S adds f over all A ⊆ S. Which other printed line must it equal?",
             "The subset sums. For each A ⊆ S there is exactly one partner B = S without A, and g(B) = 1."),
    blanks=[(9, "a[s ^ (1 << b)]", "Which set has the same bits except b?"), (24, "G[t - i][s]", "Which size must the partner have?"), (26, "ones[s] == t", "For which sets is this layer the answer?")],
    mistake=(r"""
    n = 3
    size = 1 << n

    def forward(a):
        for s in range(size):
            for b in range(n):
                if s >> b & 1:
                    a[s] += a[s ^ (1 << b)]
        return a

    f = [1, 2, 0, 1, 3, 0, 1, 1]
    print("subset sums:", forward(f[:]))
    print("and back:   ", f)
    print("splits:     ", forward(f[:]))
    """, "Set 3 becomes 5 instead of 4. It adds the finished totals of {0} and {1}, and both already contain the value of the empty set.",
             "Finish one bit for all sets before you start the next bit."),
    checks=[
        ("After the round for bit 0 of 3 bits, what is a[5] (bits 0 and 2)?", ["a₀[5] + a₀[4]", "a₀[5] + a₀[1]", "the sum over all subsets of 5"], 0,
         "Only bit 0 has been released. Bit 2 must still agree."),
        ("You need pairs (A, B) with A ∪ B = S, overlap allowed. What can you leave out?", ["The backward pass", "The layers by size", "The loop over the bits"], 1,
         "The sizes only serve to detect an overlap."),
        ("For which n does the 3ⁿ loop stop being reasonable in C++ within a second or two?", ["about 10", "about 18 to 20", "about 40"], 1,
         "3¹⁸ is about 4·10⁸ and 3²⁰ about 3.5·10⁹."),
    ],
    exit="B12-E03", prereqs=["B08-L03", "B08-L06", "B10-L03"],
    card=("How do you force two sets with union S to be disjoint in a transform method?",
          "Keep sizes apart and use only |A| + |B| = |S|."),
    glossary={"subset sum transform": "replacing a[S] by the sum of a over all subsets of S; also called zeta transform", "ranked": "split into layers by the number of elements"},
)

lesson(
    id="B12-L04", title="Turn the proof into the program", skill="constructive-proof", minutes=40,
    objective="Prove by induction that an object exists, strengthen the claim until the step works, and read the algorithm off the proof.",
    retrieve=("What are the two parts of a proof by induction?",
              "A smallest case, and a step that builds the case n from smaller cases. The step may use only what the claim really promises."),
    first="""
    Four players, each pair has played once, no draws. 1 beat 2, 2 beat 3, 3 beat 1. Player 4 beat 2 and lost to 1 and 3. Can they stand in a line so that each one beat the next?

    Take the line 1, 2, 3 for the first three. Now insert player 4. In front of 1? No, 4 lost to 1. Between 1 and 2? 1 beat 4 and 4 beat 2. It fits: 1, 4, 2, 3.

    Was that luck? Walk along the line and stop at the first player whom 4 beat. Everybody before has beaten 4. So the gap right before this player always fits. And if 4 beat nobody, the end of the line fits. No luck is involved, for any number of players.

    This little argument *is* the program. That is the pattern of this lesson.
    """,
    build="""
    **Claim:** n players who all played each other without draws can stand in a line in which each beat the next.

    **Smallest case:** one player.

    **Step:** given a line of the first n−1 players, insert player v before the first player u that v beat, or at the end.

    | insert | line before | first player beaten | line after |
    |---|---|---|---|
    | 1 | – | – | 1 |
    | 2 | 1 | none | 1, 2 |
    | 3 | 1, 2 | 1 | 3, 1, 2 |
    | 4 | 3, 1, 2 | 2 | 3, 1, 4, 2 |

    **How to work on a new problem of the kind *find any object that …*:**

    1. Solve n = 1, 2, 3, 4 by hand, or let a brute force print *all* solutions.
    2. Guess what to remove: an element, a leaf, an extreme element, a pair.
    3. Try the step. If it fails, write down which property of the smaller object was missing.
    4. Put this property into the claim. Now you must also *deliver* it for the bigger object.
    5. Repeat until the step closes. Then write the loop in the same order.

    Step 4 sounds wrong at first. The claim gets stronger, and still the proof gets easier, because the smaller case gives you more.
    """,
    reason="""
    **Correct:** let u be the first player in the line whom v beat. If u is not first, the player before u was not beaten by v. There are no draws, so this player beat v. Both new neighbours are right, and no other pair of neighbours changed.

    **Cost:** each insertion scans the line, so O(n²) lookups. With binary search it is O(n log n) lookups: keep a stretch whose left end beat v and whose right end was beaten by v. Somewhere inside it switches.

    **An example of strengthening:** cover a board of 2ⁿ × 2ⁿ squares, *with the centre square missing*, by L-shaped tiles of three squares. The step fails, because the four quarters do not have their centres missing. Now claim more: it works for *any* missing square. Put one tile in the middle so that it takes one square from each of the three complete quarters. Then all four quarters have one missing square, and the step closes.

    **Counterexample to a shortcut:** sorting by the number of wins does not work. Players with equal wins can stand in the wrong order, and even a player with more wins may have lost to the one behind.

    **An alternative to induction** is a local repair: start with any line and exchange neighbours in the wrong order. For this task it also ends, since each exchange fixes one pair of players among all pairs. In general you must find such a counting argument first. Lesson 7 is about that.

    **Checking:** many answers can be right, so tests cannot compare text. Write a checker that tests the property itself. It is short, and it finds mistakes that a comparison with a second program would miss.
    """,
    code=r"""
    import random

    def line_up(n, beat):
        line = []
        for v in range(n):
            place = 0
            while place < len(line) and not beat[v][line[place]]:
                place += 1
            line.insert(place, v)
        return line

    def broken_links(line, beat):
        return [(a + 1, b + 1) for a, b in zip(line, line[1:]) if not beat[a][b]]

    rng = random.Random(4)
    for n in (4, 7, 200):
        beat = [[False] * n for _ in range(n)]
        for a in range(n):
            for b in range(a):
                if rng.random() < 0.5:
                    beat[a][b] = True
                else:
                    beat[b][a] = True
        line = line_up(n, beat)
        shown = [v + 1 for v in line] if n < 10 else "..."
        print(n, "players:", shown, "broken links:", len(broken_links(line, beat)))
    """,
    lines={
        5: "The loop follows the induction: after round v, the line is right for the first v + 1 players.",
        7: "Walk past everybody whom v did not beat. No draws means that each of them beat v.",
        9: "Insert before the first beaten player. If the loop ran to the end, this is the end of the line, and that is right too.",
        13: "The checker looks at the promised property only. It does not know how the line was built.",
        24: "Every size gives 0 broken links. The proof says so, and the check confirms that the program matches the proof.",
    },
    predict=("What does the program print for *broken links* with 200 players?", "0. The argument does not depend on n or on who beat whom."),
    blanks=[(7, "not beat[v][line[place]]", "Whom does v have to pass?"), (9, "line.insert(place, v)", "Where does v enter?")],
    mistake=(r"""
    import random

    def line_up(n, beat):
        return sorted(range(n), key=lambda v: -sum(beat[v]))

    def broken_links(line, beat):
        return [(a + 1, b + 1) for a, b in zip(line, line[1:]) if not beat[a][b]]

    rng = random.Random(4)
    for n in (4, 7, 200):
        beat = [[False] * n for _ in range(n)]
        for a in range(n):
            for b in range(a):
                if rng.random() < 0.5:
                    beat[a][b] = True
                else:
                    beat[b][a] = True
        line = line_up(n, beat)
        shown = [v + 1 for v in line] if n < 10 else "..."
        print(n, "players:", shown, "broken links:", len(broken_links(line, beat)))
    """, "Many links are broken for 200 players. A player with more wins did not necessarily beat the next one in the list.",
             "Do not guess an order from totals. Build the line by a step whose correctness you can prove."),
    checks=[
        ("The induction step fails because the smaller object ends in the wrong place. What is a good next move?", ["Try more examples", "Add the right end to the claim and prove the stronger claim", "Use randomness"], 1,
         "The stronger claim gives you more in the step. You must also check that the new object has the property."),
        ("Why does inserting before the *first* beaten player work?", ["Because this player is the weakest", "Because everybody before has beaten v", "Because it keeps the list sorted"], 1,
         "In particular the direct neighbour on the left has beaten v."),
        ("How should a task with many right answers be tested?", ["Compare with one stored answer", "Check the required property of the printed object", "Accept everything of the right length"], 1,
         "A stored answer would reject correct solutions."),
    ],
    exit="B12-E04", prereqs=["B04-L06", "B06-L06"],
    card=("Your induction step needs a property that the claim does not promise. What do you do?",
          "Add the property to the claim, then prove that the bigger object has it as well."),
    glossary={"constructive proof": "a proof that shows how to build the object, not only that it exists", "strengthening": "proving more than asked so that the induction step has more to work with"},
)

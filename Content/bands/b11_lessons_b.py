from authoring import lesson


def at(code, piece, nth=1):
    """Line number of the nth line of `code` that contains `piece`."""
    hits = [i for i, l in enumerate(code.strip("\n").split("\n"), 1) if piece in l]
    return hits[nth - 1]


C5 = """
def beaten_before(points, top):
    n = len(points)
    answer = [0] * n
    tree = [0] * (top + 1)

    def add(y, amount):
        while y <= top:
            tree[y] += amount
            y += y & -y

    def below(y):
        y -= 1
        total = 0
        while y > 0:
            total += tree[y]
            y -= y & -y
        return total

    def solve(lo, hi):
        if hi - lo < 2:
            return
        mid = (lo + hi) // 2
        solve(lo, mid)
        solve(mid, hi)
        early = sorted(range(lo, mid), key=lambda i: points[i][0])
        late = sorted(range(mid, hi), key=lambda i: points[i][0])
        k = 0
        for j in late:
            while k < len(early) and points[early[k]][0] < points[j][0]:
                add(points[early[k]][1], 1)
                k += 1
            answer[j] += below(points[j][1])
        for i in early[:k]:
            add(points[i][1], -1)

    solve(0, n)
    return answer

points = [(3, 2), (1, 4), (4, 4), (2, 1), (5, 3), (5, 5)]
print("points :", points)
print("answers:", beaten_before(points, 5))
"""

lesson(
    id="B11-L05", title="Split the time, count across the cut", skill="offline-divide-conquer", minutes=40,
    objective="Count pairs that satisfy three conditions by splitting on the first one, sorting by the second and using a counting tree for the third.",
    retrieve=("How do you count, for each element of a list, the earlier elements that are smaller?",
              "Go from left to right with a Fenwick tree over the values: ask for the count below the value, then insert it. O(n log n)."),
    first="""
    Six runners arrive one after another. Each has two results: (3, 2), (1, 4), (4, 4), (2, 1), (5, 3), (5, 5). For every runner, count those who came *earlier* and have *both* results smaller.

    For the last one, (5, 5), these are (3, 2), (1, 4), (4, 4), (2, 1). The runner (5, 3) does not count, since 5 is not smaller than 5. So the answer is 4.

    There are three conditions: earlier, smaller first result, smaller second result. With two conditions, a Fenwick tree is enough. How do you get rid of the third?

    Cut the list in the middle. The first three are "early", the last three "late". For a pair with one runner on each side, the condition *earlier* holds automatically. You may now sort both halves by the first result without losing anything. Only two conditions are left.
    """,
    build="""
    This method is known as CDQ divide and conquer.

    1. Split the list at the middle. Pairs within the left half and pairs within the right half are solved by the same method, recursively.
    2. Now count pairs (i early, j late). Sort both halves by the first result.
    3. Go through the late ones in growing order. Before each one, insert into a Fenwick tree all early ones whose first result is strictly smaller. Store them at their *second* result.
    4. Ask the tree how many stored second results are smaller. Add this to the answer of j.
    5. Take the inserted entries out again. Do not clear the whole tree.

    For the example with the halves (3, 2), (1, 4), (4, 4) and (2, 1), (5, 3), (5, 5):

    | Late runner | Inserted before | Stored second results | Count |
    |---|---|---|---|
    | (2, 1) | (1, 4) | 4 | 0 |
    | (5, 3) | (3, 2), (4, 4) | 2, 4, 4 | 1 |
    | (5, 5) | nothing new | 2, 4, 4 | 3 |

    Inside the right half, (2, 1) counts once for (5, 3) and once for (5, 5). Inside the left half, only (3, 2) counts for (4, 4). Together: 0, 0, 1, 0, 2, 4.

    **Invariant:** each pair i < j is examined exactly once, at the cut that separates i from j for the first time.
    """,
    reason="""
    **Correct:** two different positions are together at the top, and alone at the bottom. So there is exactly one step at which a cut separates them. There, "i before j" is known, and the sweep checks the two other conditions.

    **Cost:** each of the log₂ n levels handles all n elements with O(log n) per element for the tree, and sorting. In total O(n log² n) time and O(n) memory. The sorting can be replaced by merging, as in merge sort.

    **Equal values need decisions:** "strictly smaller" means that an early runner with an equal first result must *not* be inserted yet. For "at most as large" it must. If the first condition is itself a value with ties, and not a position, sort by it and treat identical records together.

    **When answers feed into answers.** Suppose dp[j] depends on dp[i] for smaller i. Then the order must be: left half first, then the step across the cut, then the right half. Only then are all dp[i] final when they are used, and all contributions have arrived when the right half begins. For pure counting the order does not matter.

    **Updates as time:** "add a point" and "ask for a rectangle" can be written into one list. A question is influenced only by earlier additions, so "earlier" is one more condition. That is how a dynamic problem becomes a static one.

    **It must be offline:** the whole list has to be known.

    **Alternatives:** a two-dimensional tree structure answers online but needs O(n log n) memory. Bit sets cost O(n²/64), which can be fine up to about 10⁵.

    **Languages:** the recursion depth is only log₂ n. In Python, avoid creating lists at the lowest levels. For blocks of up to 16 elements a double loop is faster.
    """,
    code=C5,
    lines={
        at(C5, "y -= 1"): "Strictly smaller, so the own value is left out.",
        at(C5, "solve(lo, mid)"): "Pairs inside the halves. For counting, this could also come after the step across the cut.",
        at(C5, "early = sorted"): "The order of arrival inside a half is no longer needed, because everyone in `early` came before everyone in `late`.",
        at(C5, "points[early[k]][0] < points[j][0]"): "With `<=` the runner (5, 3) would count for an equal first result.",
        at(C5, "add(points[i][1], -1)"): "Take back only what was inserted. Clearing the tree costs O(top) at every step, O(n·top) in total.",
    },
    predict=("The runner (4, 4) is third in the list. Which earlier runners count for it?",
             "Only (3, 2). The runner (1, 4) has an equal second result. In the full answer list this position shows 1."),
    blanks=[(at(C5, "points[early[k]][0] < points[j][0]"), "<", "Do equal first results count?"),
            (at(C5, "answer[j] += below"), "points[j][1]", "Which result is left to compare?"),
            (at(C5, "for i in early[:k]"), "early[:k]", "Which entries are in the tree at this moment?")],
    mistake=(C5.replace("        for i in early[:k]:\n            add(points[i][1], -1)\n", ""),
             "All answers after the first cut are too large. Entries from old steps remain in the tree and are counted again.",
             "After each step remove exactly the entries that were inserted in it."),
    checks=[
        ("Why may both halves be sorted by the first result although the order of arrival matters?",
         ["Because the results are different", "Because every element of the left half came before every element of the right half", "Because the order is restored at the end"], 1,
         "Across the cut the time condition is always true, whatever the order inside the halves is."),
        ("dp[j] is a maximum over dp[i] of earlier, smaller elements. In which order do you work?",
         ["left, right, across", "left, across, right", "across, left, right"], 1,
         "The left values must be final before they are used, and the right half needs all contributions from the left before it starts."),
        ("The tree is cleared completely after each step. n = top = 2·10⁵. What happens?",
         ["Nothing changes", "About 4·10¹⁰ extra steps", "The result becomes wrong"], 1,
         "There are about n steps in the recursion, and each would touch the whole tree."),
    ],
    exit="B11-E05", transfer="B11-E19", prereqs=["B06-L03", "B07-L07", "B08-L05"],
    card=("How does CDQ divide and conquer remove one of three conditions?",
          "It splits on the first condition. Across the cut this condition always holds, so both halves can be sorted by the second one, and a Fenwick tree checks the third."),
    glossary={"CDQ divide and conquer": "splitting a list of events and counting only the influence of the left half on the right half",
              "sweep": "going through elements in sorted order while a data structure holds those already passed"},
)

C6 = """
from functools import lru_cache

MOVES = (1, 3, 4)

def grundy_table(limit):
    g = [0] * (limit + 1)
    for n in range(1, limit + 1):
        reachable = {g[n - m] for m in MOVES if m <= n}
        while g[n] in reachable:
            g[n] += 1
    return g

@lru_cache(maxsize=None)
def first_player_wins(piles):
    for i, n in enumerate(piles):
        for m in MOVES:
            if m <= n and not first_player_wins(piles[:i] + (n - m,) + piles[i + 1:]):
                return True
    return False

g = grundy_table(12)
print("grundy values:", g)
wrong = 0
for a in range(13):
    for b in range(13):
        guess = g[a] ^ g[b] != 0
        wrong += guess != first_player_wins((a, b))
print("wrong predictions:", wrong, "of", 13 * 13)
print("piles 5 and 8:", "first" if g[5] ^ g[8] else "second", "player wins")
"""

lesson(
    id="B11-L06", title="One number for every position of a game", skill="grundy-games", minutes=38,
    objective="Compute Grundy values for a game that falls into independent parts, combine them with XOR, and justify a pattern before you rely on it.",
    retrieve=("In Nim with several piles, who wins?",
              "The first player wins exactly if the XOR of the pile sizes is not 0."),
    first="""
    Two piles of stones. A move takes 1, 3 or 4 stones from *one* pile. Whoever cannot move loses.

    With a single pile you can work out by hand who wins. 0 stones: the player to move loses. 1: wins. 2: the only move leads to 1, so loses. 3 and 4: win by taking all.

    Now two piles, say 5 and 8. Knowing "winning" or "losing" for each pile is not enough. If both piles are winning alone, the sum may be either. You need a finer measure of a pile than yes or no.

    It exists. Every position of such a game behaves like a Nim pile of some size. This size is the **Grundy value**. For the pile of 5 it is 3, for the pile of 8 it is 1. Together they act like a Nim position with piles 3 and 1. 3 ⊕ 1 = 2 is not 0, so the first player wins.
    """,
    build="""
    **Definition:** the Grundy value of a position is the smallest number 0, 1, 2, … that is *not* the Grundy value of a position you can move to. This is called the **mex**, the minimum excluded number. A position without moves has value 0.

    | Pile | Moves lead to | Their values | Grundy value |
    |---|---|---|---|
    | 0 | | | 0 |
    | 1 | 0 | 0 | 1 |
    | 2 | 1 | 1 | 0 |
    | 3 | 2, 0 | 0, 0 | 1 |
    | 4 | 3, 1, 0 | 1, 1, 0 | 2 |
    | 5 | 4, 2, 1 | 2, 0, 1 | 3 |

    **Sum of games:** if a position consists of independent parts and a move changes exactly one part, its value is the XOR of the parts' values.

    **A move that splits a part** leads to a position that is itself a sum. Its value is the XOR of the pieces. Put this XOR into the set before you take the mex.

    1. Describe the smallest part of the game that can stand alone.
    2. List all moves of a part of size n. If a move splits it, use the XOR of the pieces.
    3. Compute the mex for n = 0, 1, 2, …
    4. The position is lost for the player to move exactly if the XOR over all parts is 0.

    **To find a winning move,** let X be the XOR of all values. Look for a part with value g and a move to a value g ⊕ X.
    """,
    reason="""
    **Why XOR:** let X be the XOR of the values. If X = 0, a move changes one value g into another one g' ≠ g, because g is not among the values it can reach. So X becomes different from 0. If X ≠ 0, some part has a 1 in the highest binary digit of X, so g ⊕ X < g. By the mex rule every smaller value can be reached. Move there, and X becomes 0. The game ends in a position with X = 0. So the player who always leaves 0 wins.

    **Moves to larger values** do exist. They do not help: the opponent can move straight back to the old value.

    **Conditions:** both players have the same moves, the game always ends, and the player who cannot move loses. Under "the last player to move loses" the rule is different. If the players have different pieces, as in chess, Grundy values do not apply.

    **Cost:** a table for sizes up to N costs O(N · number of moves). If any position of a graph can be reached, it costs one pass in reverse topological order.

    **Patterns:** for the moves 1, 3, 4 the values repeat with period 7: 0, 1, 0, 1, 2, 3, 2. For a fixed set of moves with largest move m, a repetition of m consecutive values is a *proof*, since each value depends only on the m values before it. For games that split, a seen repetition is only a guess until you check a longer stretch.

    **Counterexample:** the XOR of the pile *sizes* fails here. The piles 2 and 0 have XOR 2, but the player to move loses.

    **Languages:** the values stay small, often below 16. So a boolean array with a timestamp is the fastest set for the mex in C++ and Rust.
    """,
    code=C6,
    lines={
        at(C6, "reachable = {"): "Values of all positions after one move. For a game that splits, XORs of two values would be put in here.",
        at(C6, "while g[n] in reachable"): "The mex: count up from 0 to the first missing number.",
        at(C6, "@lru_cache"): "The direct search has no theory in it. It only knows the rules, so it is a good judge.",
        at(C6, "guess = g[a] ^ g[b]"): "The claim of the theory for two piles.",
        at(C6, 'print("wrong predictions:"'): "0 is evidence for these 169 positions. The proof above covers all of them.",
    },
    predict=("What is the Grundy value of a pile of 6?",
             "From 6 you reach 5, 3 and 2 with the values 3, 1 and 0. The smallest missing number is 2."),
    blanks=[(at(C6, "reachable = {"), "g[n - m]", "Which values does a move lead to?"),
            (at(C6, "while g[n] in reachable"), "in reachable", "When is a number not yet the mex?"),
            (at(C6, "guess = g[a] ^ g[b]"), "g[a] ^ g[b] != 0", "When does the first player win?")],
    mistake=(C6.replace("""        while g[n] in reachable:
            g[n] += 1
""", """        g[n] = max(reachable) + 1 if 0 in reachable else 0
"""),
             "Single piles are still judged correctly, but many predictions for two piles are wrong. The program takes one more than the largest reachable value instead of the smallest missing one.",
             "The mex is the first gap. Only then can a player reach *every* smaller value, and the proof needs that."),
    checks=[
        ("From a position you can move to values 0, 1, 3 and 4. What is its Grundy value?", ["2", "5", "0"], 0,
         "2 is the smallest number that does not occur."),
        ("A move splits a row into two rows with values 5 and 3. Which number belongs into the set?", ["5 and 3", "8", "6"], 2,
         "The two rows are a sum of games. 5 ⊕ 3 = 6."),
        ("Three parts have the values 2, 2 and 4. Who wins, and how?",
         ["The second player", "The first player, by bringing the third part to value 0", "The first player, with any move"], 1,
         "The XOR is 4. Changing 4 to 4 ⊕ 4 = 0 leaves 2 ⊕ 2 = 0."),
    ],
    exit="B11-E06", transfer="B11-E20", prereqs=["B05-L07", "B06-L08"],
    card=("Define the Grundy value and say how independent games are combined.",
          "The mex (smallest missing number) of the values reachable in one move. A sum of independent games has the XOR of the values, and 0 means the player to move loses."),
    glossary={"mex": "minimum excluded value: the smallest number from 0, 1, 2, … that is not in a set",
              "impartial game": "a game in which both players have the same moves in every position"},
)

C7 = """
from collections import deque

def best_choice(gain, price, needs):
    # nodes: 0 = source, 1.. = projects, then machines, last = sink
    p, m = len(gain), len(price)
    size = p + m + 2
    sink, endless = size - 1, sum(gain) + 1
    room = [[0] * size for _ in range(size)]
    for i, g in enumerate(gain):
        room[0][1 + i] = g
    for j, c in enumerate(price):
        room[1 + p + j][sink] = c
    for i, j in needs:
        room[1 + i][1 + p + j] = endless
    cut = 0
    while True:
        before = [-1] * size
        before[0] = 0
        queue = deque([0])
        while queue:
            v = queue.popleft()
            for w in range(size):
                if before[w] < 0 and room[v][w] > 0:
                    before[w] = v
                    queue.append(w)
        if before[sink] < 0:
            chosen = [i for i in range(p) if before[1 + i] >= 0]
            bought = [j for j in range(m) if before[1 + p + j] >= 0]
            return sum(gain) - cut, chosen, bought
        path, v = [], sink
        while v != 0:
            path.append((before[v], v))
            v = before[v]
        push = min(room[a][b] for a, b in path)
        for a, b in path:
            room[a][b] -= push
            room[b][a] += push
        cut += push

gain, price = [10, 4, 3], [8, 8]
profit, projects, machines = best_choice(gain, price, [(0, 0), (1, 0), (1, 1), (2, 1)])
print("profit", profit, "projects", projects, "machines", machines)
"""

lesson(
    id="B11-L07", title="Choose sets by finding a cheapest cut", skill="cut-duality", minutes=45,
    objective="Recognise selection problems with \"if this, then that\" rules as minimum cuts, build the network, and read the chosen set from the final flow.",
    retrieve=("What does the max-flow min-cut theorem say?",
              "The largest flow from source to sink equals the smallest total capacity of edges whose removal separates them."),
    first="""
    A workshop can do three projects. They earn 10, 4 and 3. There are two machines, each for 8. Project 0 needs machine 0. Project 1 needs both. Project 2 needs machine 1. A machine is bought once and can serve several projects.

    All projects: 17 − 16 = 1. Only project 0: 10 − 8 = 2. That is the best.

    Turn the question around. Imagine that all 17 are already in your pocket. Then you *lose* something in two ways: for each project you drop, you lose its gain. For each machine you buy, you lose its price. The rule is: if you keep a project, you must pay for its machines.

    You want to lose as little as possible: 4 + 3 + 8 = 15. Losing means *cutting*. And a rule that forbids a combination is an edge that is too expensive to cut.
    """,
    build="""
    A **cut** divides the nodes into a source side S and a sink side T. Its price is the sum of the capacities of all edges that go *from S to T*. Edges from T to S are free.

    Give both sides a meaning: S = "yes" (do the project, buy the machine), T = "no".

    | Decision | Loss | Edge |
    |---|---|---|
    | project i: no | gain i | source → project i, capacity gain i |
    | machine j: yes | price j | machine j → sink, capacity price j |
    | project i yes, but machine j no | forbidden | project i → machine j, capacity "endless" |

    Check the first line: if project i is on the T side, the edge source → project goes from S to T, and its gain is lost. That is what we want.

    1. Write down what each binary decision costs.
    2. Turn each single cost into an edge from the source or to the sink.
    3. Turn "x yes and y no costs c" into an edge x → y with capacity c.
    4. Best result = sum of all gains − minimum cut.
    5. After the maximum flow, everything still reachable from the source belongs to S.

    **A soft rule** works the same way: "if x and y are separated, pay c" becomes two edges x → y and y → x, each with capacity c.
    """,
    reason="""
    **Correct:** every assignment of yes and no is a cut and the other way round. The price of the cut is the sum of the losses, by the table. A cut that breaks a hard rule contains an endless edge and costs more than dropping everything. So the smallest cut is a legal choice with the smallest loss.

    **Proof of optimality for free:** a flow of the same size as your cut shows that no cheaper cut exists. In the example the flow is 8 through machine 0 and 7 through machine 1. No choice can lose less than 15.

    **Which rules fit?** A cost for "x = 1 and y = 0". So also costs for being *different*. A reward for being different, or a cost for "both yes", does not fit directly. If the conflicts form a bipartite graph, flip the meaning of yes and no on one side. Without that, such problems are hard in general.

    **Cost:** that of a maximum flow. With Dinic's algorithm networks with some thousand nodes are no problem. The code here uses a matrix and breadth-first paths, which is fine for small examples.

    **Large grids:** if the network is a flat map, a cut is a line across the map. Then a shortest path along the line finds it, and you need no flow at all.

    **Edge case:** a project with gain 0, or several best choices. The set reachable from the source is the smallest one among all best choices.

    **Languages:** "endless" must be larger than the sum of all real losses, but adding it must not overflow. Take that sum plus 1, not the largest number of the type.
    """,
    code=C7,
    lines={
        at(C7, "sink, endless = "): "More than all gains together. Cutting such an edge can never be cheapest.",
        at(C7, "room[0][1 + i] = g"): "Dropping the project cuts this edge.",
        at(C7, "room[1 + p + j][sink] = c"): "Buying the machine puts it on the source side, which cuts this edge.",
        at(C7, "room[1 + i][1 + p + j] = endless"): "Direction matters: from the project to what it needs. The other way round, machines would need projects.",
        at(C7, "chosen = "): "After the last round, reachable from the source means \"yes\".",
    },
    predict=("The price of machine 1 falls to 5. What is the best choice now?",
             "All three projects: 17 − 13 = 4. Project 0 alone still gives 2."),
    blanks=[(at(C7, "room[1 + i][1 + p + j] = endless"), "room[1 + i][1 + p + j]", "From where to where does \"needs\" point?"),
            (at(C7, "return sum(gain) - cut"), "sum(gain) - cut", "You started with everything in your pocket. What remains?"),
            (at(C7, "bought = "), "before[1 + p + j] >= 0", "Which machines are on the source side?")],
    mistake=(C7.replace("room[1 + i][1 + p + j] = endless", "room[1 + p + j][1 + i] = endless"),
             "It reports a profit of 17 with all projects and no machine. The rule edges point the wrong way, so no path reaches the sink, and nothing has to be cut.",
             "Forbidden is \"project yes, machine no\". The edge must lead from the yes side to the no side: project → machine."),
    checks=[
        ("Two tasks should run on the same computer. Otherwise 6 seconds are lost. How do you model that?",
         ["One edge with capacity 6 in one direction", "An edge with capacity 6 in each direction", "Both tasks become one node"], 1,
         "Either of the two can be on the source side. Exactly one of the two edges is then cut."),
        ("Which rule does *not* fit directly?",
         ["If A is chosen, B must be chosen", "A and B may not both be chosen", "A chosen and B not chosen costs 5"], 1,
         "It punishes two equal decisions. It fits only after flipping the meaning of one of them, which needs a bipartite conflict graph."),
        ("How can you convince somebody that a cut of 15 is the cheapest?",
         ["Show a flow of 15", "Show that all other cuts were tried", "Run the program twice"], 0,
         "Every flow is at most as large as every cut. Equal numbers prove that both are optimal."),
    ],
    exit="B11-E07", transfer="B11-E17", prereqs=["B09-L05"],
    card=("In a cut model with S = yes, which edge expresses \"if x is chosen, y must be chosen too\"?",
          "An edge x → y with endless capacity. It is cut only if x is on the source side and y on the sink side."),
    glossary={"cut": "a division of the nodes into a source side and a sink side; its price counts the edges from the first to the second",
              "duality": "two problems with the same optimal value, so that a solution of one proves the other optimal"},
)

C8 = """
def reduce(basis, x):
    for bit in range(59, -1, -1):
        if x >> bit & 1 and basis[bit]:
            x ^= basis[bit]
    return x

def build(numbers):
    basis = [0] * 60
    for x in numbers:
        x = reduce(basis, x)
        if x:
            basis[x.bit_length() - 1] = x
            print("keep", format(x, "04b"))
        else:
            print("nothing new")
    return basis

def largest(basis):
    best = 0
    for bit in range(59, -1, -1):
        best = max(best, best ^ basis[bit])
    return best

numbers = [6, 5, 14, 8]
basis = build(numbers)
rank = sum(b > 0 for b in basis)
print("rank", rank, "so", 2 ** rank, "different results, each in", 2 ** (len(numbers) - rank), "ways")
for target in [11, 1]:
    print(target, "possible" if reduce(basis, target) == 0 else "impossible")
print("largest result", largest(basis))
"""

lesson(
    id="B11-L08", title="A small set that explains all XOR sums", skill="xor-basis", minutes=35,
    objective="Reduce a list of numbers to a basis for XOR, and use it to test, count and maximise the results of subsets.",
    retrieve=("What are x ⊕ x and x ⊕ 0?",
              "0 and x. So taking a number twice is the same as not taking it."),
    first="""
    Four cards show 6, 5, 14 and 8, in binary 0110, 0101, 1110 and 1000. You pick some cards and combine them with XOR. Which results are possible?

    There are 16 selections. But 6 ⊕ 14 = 8. So the card 8 brings nothing that 6 and 14 cannot do already. With 6, 5 and 14 you get 8 different results, and each of them arises from exactly 2 of the 16 selections.

    This reminds of arrows in space. Two arrows span a plane, and a third arrow within this plane adds nothing. XOR on binary numbers follows the same rules as adding arrows, with only 0 and 1 as factors.

    A smallest set of numbers that still gives all results is a **basis**. For numbers below 2⁶⁰ it never has more than 60 members, even if you start with a million cards.
    """,
    build="""
    Keep at most one number per highest binary digit. `basis[b]` is either 0 or a number whose highest digit is b.

    **Insert x:** go from the high digits to the low ones. If x has a 1 at digit b and `basis[b]` exists, replace x by x ⊕ basis[b]. This removes the 1. If something is left at the end, store it at its highest digit. If 0 is left, x was already explained.

    | Card | Steps | Result |
    |---|---|---|
    | 0110 | nothing stored yet | store at digit 2 |
    | 0101 | digit 2: ⊕ 0110 = 0011 | store 0011 at digit 1 |
    | 1110 | digit 3 is empty, digit 2: ⊕ 0110 = 1000 | store 1000 at digit 3 |
    | 1000 | digit 3: ⊕ 1000 = 0000 | nothing new |

    **Invariant:** the XOR results of the stored numbers are exactly the results of all inserted cards.

    What you can read from the basis, with r stored numbers and n cards:

    - **Possible?** Reduce the target. It is possible exactly if 0 is left.
    - **How many different results?** 2^r.
    - **How many selections per result?** 2^(n − r), the same for every possible result.
    - **Largest result:** start with 0. From the highest digit down, apply `basis[b]` whenever this makes the number larger.
    """,
    reason="""
    **Insertion is correct:** replacing x by x ⊕ b, with b already available, does not change the set of possible results, because x = (x ⊕ b) ⊕ b. So the invariant holds after each step.

    **The reduction test:** the stored numbers have different highest digits. If the target t is a combination, the largest stored number used decides the highest digit of t, so the reduction must use exactly this one. By induction everything is removed. If t is no combination, 0 can never remain.

    **All results are equally frequent:** take one selection for the result t. Combining it with each selection that gives 0 yields all selections for t. The selections for 0 number 2^(n − r), as each of the n − r unnecessary cards can be chosen freely and the rest is then determined.

    **Maximum:** a 1 at a higher digit is worth more than all lower digits together. So decide from the top. For each digit there is at most one stored number that decides it.

    **Cost:** O(B) per insertion for numbers with B digits, or O(B²/word size) for long bit vectors.

    **Removing a card** is not supported. If you know when each card leaves, keep the cards that leave latest in the basis. Or use the segment tree over time.

    **Alternative for few cards:** meet in the middle. It also handles questions with sums, which a basis cannot.

    **Other uses:** cycles in a graph form such a space: the XOR of two cycles is a set of edges with even degree everywhere. Its rank is m − n + c for c connected parts.

    **Languages:** use unsigned 64-bit types in C++ and Rust. `63 - clz(x)` or `leading_zeros` finds the highest digit in one step.
    """,
    code=C8,
    lines={
        at(C8, "for bit in range(59"): "From high to low. A stored number may switch on lower digits, which are then treated later.",
        at(C8, "x ^= basis[bit]"): "Removes the 1 at this digit. The meaning of x as a combination is kept.",
        at(C8, "basis[x.bit_length() - 1] = x"): "The highest digit of the rest has no stored number yet, otherwise it would have been removed.",
        at(C8, "best = max(best, best ^ basis[bit])"): "Take the number exactly if digit b is still 0. An empty place holds 0 and changes nothing.",
        at(C8, "rank = "): "The number of cards that really brought something new.",
    },
    predict=("A fifth card 11 (1011) is added. What changes?",
             "11 ⊕ 8 = 3, and 3 ⊕ 3 = 0. Nothing new. The number of results stays 8, but each now arises in 4 ways."),
    blanks=[(at(C8, "x ^= basis[bit]"), "x ^= basis[bit]", "How do you remove the 1 at this digit?"),
            (at(C8, "basis[x.bit_length() - 1] = x"), "x.bit_length() - 1", "At which place is the rest stored?"),
            (at(C8, "reduce(basis, target) == 0"), "== 0", "What must be left of a possible target?")],
    mistake=(C8.replace("        x = reduce(basis, x)\n", ""),
             "It stores 6, then overwrites it with 5, because both have the highest digit 2. Later 8 overwrites 14. The rank becomes 2 instead of 3, and 11 is reported as impossible, although 6 ⊕ 5 ⊕ 8 = 11.",
             "Reduce a number before you store it. Then its place is guaranteed to be free."),
    checks=[
        ("10 cards, rank 7. In how many ways can the result 0 be produced, counting the empty selection?", ["1", "8", "128"], 1,
         "2^(10 − 7) = 8. The empty selection is one of them."),
        ("The target 9 is reduced and 1 is left. What does that mean?",
         ["9 is possible with one more card", "9 is impossible", "The basis is broken"], 1,
         "A rest different from 0 cannot be explained by the cards."),
        ("Go through the cards from large to small and take a card if it makes the result larger. Why does this fail without a basis?",
         ["It does not fail", "An early choice can block a better combination of smaller cards", "Because cards may be equal"], 1,
         "Cards 12, 10 and 5: after 12 neither 10 nor 5 helps. But 10 ⊕ 5 = 15. In a basis every highest digit belongs to one number, so an early choice blocks nothing."),
    ],
    exit="B11-E08", transfer="B11-E21", prereqs=["B05-L07", "B08-L05"],
    card=("How do you test whether a target is an XOR of some of the given numbers?",
          "Build a basis with one number per highest digit. Reduce the target from the highest digit down. It is possible exactly if 0 is left."),
    glossary={"basis": "a smallest set of numbers whose XOR combinations give all results",
              "rank": "the number of members of a basis"},
)

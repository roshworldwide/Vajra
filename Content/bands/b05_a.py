import textwrap

from authoring import lesson


def _at(code, notes):
    """Map a snippet of a source line to its line number, so notes stay attached when code moves."""
    rows = textwrap.dedent(code).strip("\n").split("\n")
    return {next(i for i, r in enumerate(rows, 1) if key in r): why for key, why in notes.items()}


def _gap(code, *items):
    rows = textwrap.dedent(code).strip("\n").split("\n")
    return [(next(i for i, r in enumerate(rows, 1) if hide in r), hide, hint) for hide, hint in items]


_BFS = """
from collections import deque
from itertools import permutations

roads = {("A", "B"): 9, ("A", "C"): 2, ("C", "D"): 2, ("D", "B"): 2,
         ("D", "E"): 1, ("B", "E"): 4}
near = {}
for (u, v), price in roads.items():
    near.setdefault(u, []).append((v, price))
    near.setdefault(v, []).append((u, price))


def fewest_roads(start, goal):
    dist, came_from = {start: 0}, {start: None}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v, _ in near[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                came_from[v] = u
                queue.append(v)
    path = [goal]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return dist, path[::-1]


def price_of(path):
    legs = [dict(near[u]).get(v) for u, v in zip(path, path[1:])]
    return None if None in legs else sum(legs)


dist, path = fewest_roads("A", "B")
print("roads from A:", dist)
print("fewest roads:", path, "price", price_of(path))
middles = [m for k in range(4) for m in permutations("CDE", k)]
tries = [["A", *m, "B"] for m in middles]
cheapest = min((t for t in tries if price_of(t) is not None), key=price_of)
print("lowest price:", cheapest, "price", price_of(cheapest))
"""

lesson(
    id="B05-L01", title="Spread out in rings", skill="bfs-fewest-edges", minutes=26,
    objective="Compute the fewest edges from a start to every reachable place, recover one route, and explain why this route need not have the smallest total weight.",
    retrieve=("Which end of a queue do items enter, and which end do they leave?",
              "They enter at the back and leave at the front. The item that has waited longest leaves first."),
    first="""
    Five towns: A, B, C, D, E. Roads join A–B, A–C, C–D, D–B, D–E and B–E. You stand in A and ask how many roads you need to reach each town.

    Drop a stone into water at A. The first ring touches the towns one road away: B and C. The second ring touches the towns next to those that are still dry: D and E. No third ring is needed. The ring number is the answer for each town.

    A **graph** is a set of places, called **nodes**, joined by links, called **edges**. Exploring it ring by ring is called **breadth-first search**, or BFS.

    Water treats every road as equally long. Real roads are not. The road A–B may cost 9 while A–C–D–B costs 2 + 2 + 2 = 6. The rings count roads and never look at prices.
    """,
    build="""
    **Input:** the links, a start and a goal. **Output:** the fewest links to every reachable place, and one route to the goal.

    | leaves the queue | new places | distance given | queue afterwards |
    |---|---|---|---|
    | A | B, C | 1 | B, C |
    | B | D, E | 2 | C, D, E |
    | C | none | – | D, E |
    | D | none | – | E |
    | E | none | – | empty |

    **Invariant:** the queue holds places in nondecreasing order of distance, and those distances differ by at most 1. A place has a distance as soon as it has been put in the queue.

    1. Give the start distance 0 and put it in the queue.
    2. Take the place at the front.
    3. For each neighbour without a distance: give it this distance plus 1, remember where you came from, and put it in the queue.
    4. When the queue is empty, places without a distance cannot be reached.
    5. For a route, walk back from the goal through the remembered places and reverse the list.
    """,
    reason="""
    **Correct:** suppose every place at distance d has entered the queue before any place at distance d + 1. When the d-places leave, they give d + 1 to exactly their unmarked neighbours. A place whose best route has d + 1 links has a neighbour at distance d, so it is found in time. A smaller number would contradict its best route.

    **Terminates:** each place enters the queue at most once, because it gets its distance when it enters.

    **Cost:** O(V + E) time for V places and E links, with neighbour lists. O(V) memory.

    **Counterexample for prices:** from A to B, the fewest roads is 1 and its price is 9. The route A, C, D, B has 3 roads and costs 6. Fewest edges and smallest total weight are two different questions. BFS answers only the first, unless all weights are equal. The program finds the cheapest route by trying every order of the middle towns, which is hopeless beyond about ten towns. Band B06 solves the weighted question properly.

    **Alternative:** exploring as deep as possible first also reaches every place. The number of links it happens to use can be far from the minimum.

    **Languages:** use `collections.deque` in Python, because `list.pop(0)` moves all remaining items. C++ has `std::queue`, and Rust has `VecDeque`. In both, number the places from 0 and keep the distances in an array filled with −1.
    """,
    code=_BFS,
    lines=_at(_BFS, {
        "near.setdefault(v, [])": "Roads work in both directions, so each one is stored twice. Leave this line out and B cannot get back to A.",
        "dist, came_from =": "Having an entry in `dist` doubles as the mark “already found”. The start is found at distance 0.",
        "u = queue.popleft()": "The oldest place first. With `pop()` the newest would come first, and the numbers would no longer be minimal.",
        "if v not in dist": "First discovery wins. A later discovery can never be shorter.",
        "dist[v] = dist[u] + 1": "Mark when entering the queue, not when leaving. Otherwise a place can enter several times.",
        "while came_from[path[-1]]": "Walk backwards. Each place remembers one predecessor, so there is nothing to choose.",
        "cheapest = min(": "The slow referee: every order of the middle towns. It proves that the ring route is not the cheapest one.",
    }),
    predict=("Lower the price of A–B from 9 to 1. Which of the two printed routes changes?",
             "Only the cheapest one: it becomes A, B with price 1. The route with the fewest roads was A, B already, and BFS never read the price."),
    blanks=_gap(_BFS, ("queue.popleft()", "Which waiting place has the smallest distance?"),
                ("if v not in dist", "How do you know that a place is new?"),
                ("dist[u] + 1", "How many roads does the neighbour need?")),
    mistake=(_BFS.replace("queue.popleft()", "queue.pop()"),
             "It reports 3 roads for E, although A–B–E needs only 2. The program ran deep through C and D first and marked E from there.",
             "Take from the front. The proof needs the places in order of distance."),
    checks=[
        ("When does a place get its distance?", ["When it leaves the queue", "When it enters the queue", "After the queue is empty"], 1,
         "Marking on entry stops a second neighbour from adding the same place again."),
        ("Every road costs exactly 5. Is the route with the fewest roads also the cheapest?", ["Yes, the price is 5 times the number of roads", "No, prices always need another method", "Only without closed circuits"], 0,
         "With equal prices, fewer roads always means a lower total. The questions differ only when prices differ."),
        ("Place X never receives a distance. What have you learned?", ["X is far away", "The queue was too small", "No route leads from the start to X"], 2,
         "BFS explores everything reachable. Report −1 or “unreachable”, not 0."),
    ],
    exit="B05-E01", transfer="B05-E20",
    card=("BFS gives the route with the fewest edges. Give a tiny example where another route has a smaller total weight.",
          "A–B costs 9, and A–C–D–B costs 2 + 2 + 2 = 6. One edge against three, but 9 against 6."),
    prereqs=("B03-L08",),
    glossary={"graph": "places (nodes) joined by links (edges)", "breadth-first search": "exploring a graph in rings of equal distance from the start"},
)

_DFS = """
def groups(n, links):
    near = [[] for _ in range(n)]
    for u, v in links:
        near[u].append(v)
        near[v].append(u)
    seen = [False] * n
    found = []
    for start in range(n):
        if seen[start]:
            continue
        seen[start] = True
        to_visit = [start]
        group = []
        while to_visit:
            u = to_visit.pop()
            group.append(u)
            for v in near[u]:
                if not seen[v]:
                    seen[v] = True
                    to_visit.append(v)
        found.append(sorted(group))
    return found


links = [(0, 3), (3, 5), (1, 4), (5, 0)]
result = groups(7, links)
print("groups:", result)
print("how many:", len(result), "largest:", max(map(len, result)))
print("a long chain:", len(groups(50000, [(i, i + 1) for i in range(49999)])))
"""

lesson(
    id="B05-L02", title="Who is connected to whom?", skill="dfs-components", minutes=22,
    objective="Split a graph into its connected groups with one shared set of marks, and process each group without deep recursion.",
    retrieve=("BFS from one start leaves some places without a distance. What do these places have in common?",
              "None of them can be reached from that start. They belong to other parts of the graph."),
    first="""
    Seven people, numbered 0 to 6, are at a party. Friendships: 0–3, 3–5, 1–4, 5–0. A piece of news starts with person 0. It reaches 3 and 5 and stops there. 1 and 4 never hear it. 2 and 6 have no friends here and form groups of one.

    To find all the groups, go down the guest list. Is this guest already in a group? Then skip them. If not, start a new group and follow friendships until nobody new turns up.

    Such a group is a **connected component**. Following links as far as they lead and then returning to the last open choice is **depth-first search**, or DFS.

    News at a party can fade or change. A component is exact: two people belong to the same one precisely when some chain of friendships joins them.
    """,
    build="""
    **Input:** the number of nodes and the links. **Output:** the groups of connected nodes.

    | start | seen before? | visit order | group |
    |---|---|---|---|
    | 0 | no | 0, 5, 3 | 0, 3, 5 |
    | 1 | no | 1, 4 | 1, 4 |
    | 2 | no | 2 | 2 |
    | 3 | yes | – | – |
    | 4 | yes | – | – |
    | 5 | yes | – | – |
    | 6 | no | 6 | 6 |

    **Invariant:** a marked node is either finished or waiting in `to_visit`, and it belongs to the current group or to an earlier one.

    1. Build neighbour lists. Each link appears at both ends.
    2. Go through all nodes. Skip the marked ones.
    3. For an unmarked node, mark it and put it on a stack.
    4. Pop a node, add it to the group, mark and push its unmarked neighbours. Repeat until the stack is empty.
    5. The group is complete. Continue with the next node.

    Anything you want to know about a group, such as its size, its sum or its smallest member, can be collected in step 4.
    """,
    reason="""
    **Correct:** the walk only follows links, so everything it collects is connected to the start. Conversely, take any node joined to the start by a chain. Walk along the chain. If a node on it is marked, its neighbours get marked when it is popped, so the next node gets marked as well. The whole chain ends up in the group.

    **Terminates:** each node is pushed at most once.

    **Cost:** O(V + E) time and memory. Starting from every node with a *fresh* set of marks would cost O(V·(V + E)) and find every group many times.

    **Edge cases:** a node without links is a group of its own. If you loop over the links instead of over the nodes, you never see it.

    **Recursion or stack?** The recursive version is shorter. On a chain of 50,000 nodes it goes 50,000 calls deep. Python stops at about 1,000 by default. C++ and Rust have no such check, so a deep recursion can crash the program with a stack overflow. The explicit list used here lives in ordinary memory and has no such limit.

    **Alternative:** BFS finds the same groups. For groups the order does not matter, so choose the one you can write without mistakes. If links arrive one at a time and you must answer questions in between, a union–find structure is better. That is lesson B06-L02.
    """,
    code=_DFS,
    lines=_at(_DFS, {
        "near[v].append(u)": "The link works both ways. If it is stored once, a group can fall into pieces.",
        "for start in range(n)": "Every node gets a chance to start a group. That is how nodes without any link are counted.",
        "if seen[start]": "This node was collected by an earlier walk. Starting again would report its group twice.",
        "u = to_visit.pop()": "The newest node first makes this depth-first. For groups, taking the oldest works equally well.",
        "seen[v] = True": "Mark at the push. If you mark at the pop, a node with two marked neighbours enters the stack twice.",
        "print(\"a long chain:\"": "50,000 nodes in one line. The recursive version would exceed Python's default depth here.",
    }),
    predict=("Add the link 4–5. How many groups are there now?",
             "Three. The groups 0, 3, 5 and 1, 4 merge, while 2 and 6 stay alone."),
    blanks=_gap(_DFS, ("for start in range(n)", "Which nodes could be the first of a new group?"),
                ("if not seen[v]", "Which neighbours still have to be visited?"),
                ("to_visit.append(v)", "Where does a newly found node wait?")),
    mistake=(_DFS.replace("    for start in range(n):\n", "    for start in {u for u, v in links}:\n"),
             "It reports 2 groups instead of 4. Persons 2 and 6 have no links, so they never appear as a start.",
             "Loop over all nodes, not over the nodes that occur in links."),
    checks=[
        ("There are 10 nodes and no links at all. How many groups?", ["0", "1", "10"], 2, "Each node alone is a group."),
        ("Why is one shared list of marks enough for all starts?", ["Groups never overlap", "The links are sorted", "Each group has the same size"], 0,
         "If two groups shared a node, a chain through it would join them, so they would be one group."),
        ("What is the main risk of the recursive version on long chains?", ["It visits nodes twice", "The call depth can grow to the number of nodes", "It finds too many groups"], 1,
         "A chain of 50,000 nodes gives 50,000 nested calls. An explicit stack avoids that."),
    ],
    exit="B05-E02", transfer="B05-E20",
    card=("How do you count connected groups in O(V + E)?",
          "Go through all nodes with one shared set of marks. Each unmarked node starts a new group, and a walk marks everything it can reach."),
    prereqs=("B05-L01",),
    glossary={"connected component": "a largest set of nodes in which every two are joined by a chain of links", "depth-first search": "following links as deep as possible before going back"},
)

_LINEAR = """
from functools import lru_cache

calls = 0


def ways(n):
    global calls
    calls += 1
    if n < 0:
        return 0
    if n == 0:
        return 1
    return ways(n - 1) + ways(n - 3)


@lru_cache(maxsize=None)
def ways_memo(n):
    if n < 0:
        return 0
    if n == 0:
        return 1
    return ways_memo(n - 1) + ways_memo(n - 3)


def ways_table(n):
    table = [1] + [0] * n
    for i in range(1, n + 1):
        table[i] = table[i - 1] + (table[i - 3] if i >= 3 else 0)
    return table[n]


for n in (6, 15, 30):
    calls = 0
    ways_memo.cache_clear()
    answer = ways(n)
    print(n, "ways", answer, "plain calls", calls, "| memo", ways_memo(n), "computed", ways_memo.cache_info().misses, "| table", ways_table(n))
"""

lesson(
    id="B05-L03", title="Solve each small question once", skill="dp-linear", minutes=26,
    objective="Turn a recursive rule over positions into a memoised function and into a table, and explain with counts why the plain recursion is too slow.",
    retrieve=("What are the two parts of every correct recursive function?",
              "A case that is answered directly, and a step that calls the function on a smaller case."),
    first="""
    A staircase has 6 steps. You climb 1 step or 3 steps at a time. In how many ways can you reach the top?

    Do not list them. Ask about the **last** move. You arrived either from step 5 or from step 3. So the number of ways to step 6 is ways(5) + ways(3). The same question returns with smaller numbers.

    ways(0) = 1: standing at the bottom, there is one way, which is to do nothing. Then come ways(1) = 1, ways(2) = 1, ways(3) = 2, ways(4) = 3, ways(5) = 4, ways(6) = 6.

    If you compute ways(5) and later ways(3) from scratch, you compute ways(3) twice, because ways(5) needed it on the way down. Write each answer on a sticky note and look there first. That is **memoization**. Filling in all the notes from the bottom up is **dynamic programming**, or DP. Notes pay off only if the same question really comes back.
    """,
    build="""
    **Input:** the number of steps n. **Output:** the number of ways to climb them with moves of 1 and 3.

    **State:** the step you stand on. **Meaning:** `table[i]` is the number of ways to reach step i.

    | i | from i − 1 | from i − 3 | table[i] |
    |---|---|---|---|
    | 0 | – | – | 1 |
    | 1 | 1 | – | 1 |
    | 2 | 1 | – | 1 |
    | 3 | 1 | 1 | 2 |
    | 4 | 2 | 1 | 3 |
    | 5 | 3 | 1 | 4 |
    | 6 | 4 | 2 | 6 |

    **Invariant:** when row i is computed, all rows below i already hold their final values.

    1. Say in one sentence what a table entry means. If you cannot, stop and think again.
    2. Fill in the entry that needs no other entry.
    3. For every other entry, look at the last move and combine the entries it could have come from.
    4. Choose an order in which each entry is ready before it is needed.
    5. Read the answer from the entry that describes the whole task.
    """,
    reason="""
    **Correct:** each way to reach step i has exactly one last move. The ways ending with a 1-move and the ways ending with a 3-move do not overlap, and together they are all ways. So the sum counts each way once. With induction from ways(0) = 1, every entry is right.

    **Naive recursion against notes:** the plain function follows every single path. For n = 30 it needs about 251,000 calls, and each further step multiplies that by about 1.47. With notes, there is one computation per different argument: 33 for n = 30, counting the few below zero. Same rule, same answers, a different amount of repeated work.

    **When does a note not help?** If the calls never repeat an argument, as in walking through a list once, notes only cost memory. And a note must be labelled with *everything* the answer depends on. If the answer also depends on the coins you have left, the step number alone is a wrong label.

    **Cost:** O(n) additions and O(n) memory. Because each row looks back only three rows, three variables would be enough.

    **Memo or table?** The memo version follows the recursive thought and computes only what is needed, but it can hit the recursion limit. The table needs an order, and then it has no depth problem.

    **Languages:** the numbers grow quickly. Python keeps them exact. In C++ and Rust, a 64-bit integer overflows for large n, so tasks usually ask for the result modulo some number.
    """,
    code=_LINEAR,
    lines=_at(_LINEAR, {
        "calls += 1": "The counter makes the wasted work visible. It is not part of the method.",
        "if n < 0": "Jumping below the ground is not a way. It contributes 0.",
        "if n == 0": "One way to stay where you are. With 0 here, every other value would be 0 as well.",
        "return ways(n - 1)": "The last move was 1 or 3. The two groups of ways do not overlap, so adding is right.",
        "@lru_cache": "The only difference from the plain version: remember each answer by its argument.",
        "table[i] = table[i - 1]": "Same rule as the recursion, but the smaller entries already exist. `i >= 3` guards the first rows.",
        "ways_memo.cache_clear()": "Empty the notes, so that each row of the output shows the full cost for that n.",
    }),
    predict=("Is ways(7) equal to 8, 9 or 10?",
             "9. The last move comes from step 6 or step 4: 6 + 3 = 9."),
    blanks=_gap(_LINEAR, ("ways(n - 1) + ways(n - 3)", "Where could the last move have started?"),
                ("table = [1] + [0] * n", "Which entry is known without any work?"),
                ("table[i - 1] + (table[i - 3] if i >= 3 else 0)", "Which finished entries lead to step i?")),
    mistake=(_LINEAR.replace("""    if n == 0:
        return 1
    return ways_memo""", """    if n == 0:
        return 0
    return ways_memo""").replace("table = [1] + [0] * n", "table = [0] + [0] * n"),
             "The memo and the table print 0 for every n, while the plain recursion is right. All sums are built from zeros.",
             "The empty climb is one way. Decide what the smallest case means before you write 0 out of habit."),
    checks=[
        ("What does memoization change?", ["The rule", "How often each case is computed", "The answers"], 1,
         "The recursive rule and the results stay the same. Repeated cases are looked up."),
        ("The last move is 2 or 5 steps instead. What is the new rule?", ["ways(n − 2) + ways(n − 5)", "ways(n) = 2 · ways(n − 5)", "ways(n − 1) + ways(n − 3)"], 0,
         "Look at where the last move started: 2 or 5 steps below."),
        ("A function depends on the position and on the money left. You store results by position only. What happens?",
         ["It is slower, but correct", "Python raises an error", "A result for one amount of money is reused for another amount"], 2,
         "The note has an incomplete label. The program runs and gives wrong answers."),
    ],
    exit="B05-E03", transfer="B05-E19",
    card=("What must the key of a memo contain?",
          "Everything the answer depends on. If two calls can have different answers, they need different keys."),
    prereqs=("B02-L08",),
    glossary={"memoization": "storing the result of a function call and reusing it for the same arguments", "state": "the information that fully determines a smaller question"},
)

_GRID = """
def cheapest(cost):
    rows, cols = len(cost), len(cost[0])
    best = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            options = []
            if r > 0:
                options.append(best[r - 1][c])
            if c > 0:
                options.append(best[r][c - 1])
            best[r][c] = cost[r][c] + (min(options) if options else 0)
    return best


def always_cheaper_step(cost):
    r = c = 0
    total = cost[0][0]
    while (r, c) != (len(cost) - 1, len(cost[0]) - 1):
        steps = [(r + 1, c), (r, c + 1)]
        steps = [(y, x) for y, x in steps if y < len(cost) and x < len(cost[0])]
        r, c = min(steps, key=lambda p: cost[p[0]][p[1]])
        total += cost[r][c]
    return total


cost = [[1, 2, 9],
        [4, 9, 9],
        [1, 1, 1]]
for row in cheapest(cost):
    print(row)
print("table:", cheapest(cost)[-1][-1])
print("cheaper neighbour each time:", always_cheaper_step(cost))
"""

lesson(
    id="B05-L04", title="A table with two directions", skill="dp-grid", minutes=24,
    objective="Define a table over rows and columns, fill it in an order in which each cell's sources are ready, and treat the borders without inventing values.",
    retrieve=("What is the first thing to write down before you fill a DP table?",
              "One sentence that says what an entry means."),
    first="""
    A robot walks across a 3 × 3 floor from the top left tile to the bottom right tile. It moves only right or down. Every tile has a price:

    ```
    1 2 9
    4 9 9
    1 1 1
    ```

    A robot that always takes the cheaper neighbour goes right first, because 2 is less than 4. After that every way on leads through a 9, and it pays 1 + 2 + 9 + 1 + 1 = 14. Going down first costs 1 + 4 + 1 + 1 + 1 = 8.

    So ask a better question on every tile: "what is the cheapest way to **get here**?" The robot arrives from above or from the left. If both answers are known, the tile's own answer is the smaller one plus the tile's price.

    The rows depend on two directions now, and this is called DP on a **grid**. It works because the robot never goes back. If it could move in all four directions, no order of the tiles would have every answer ready in time.
    """,
    build="""
    **Input:** a table of prices. **Output:** the cheapest total from the top left to the bottom right, moving right or down.

    **Meaning:** `best[r][c]` is the smallest total of a route that ends on tile (r, c), including its price.

    | | c = 0 | c = 1 | c = 2 |
    |---|---|---|---|
    | r = 0 | 1 | 1 + 2 = 3 | 3 + 9 = 12 |
    | r = 1 | 1 + 4 = 5 | min(3, 5) + 9 = 12 | min(12, 12) + 9 = 21 |
    | r = 2 | 5 + 1 = 6 | min(12, 6) + 1 = 7 | min(21, 7) + 1 = 8 |

    **Invariant:** when a tile is computed, the tile above and the tile to the left are final.

    1. Go row by row, from left to right.
    2. Collect the possible sources: above if there is a row above, left if there is a column to the left.
    3. The start has no source. Its total is its own price.
    4. Otherwise take the smallest source and add the price.
    5. The answer is in the last tile.

    To recover the route, start at the end and step to the source whose total plus the current price gives the current total.
    """,
    reason="""
    **Correct:** a cheapest route to (r, c) ends with a step from above or from the left. The part before that step must itself be a cheapest route to that source, since otherwise replacing it would lower the total. So the minimum over the sources, plus the price, is right for (r, c). By induction in reading order, every tile is right.

    **Cost:** O(R·C) time and memory. The number of routes is far larger: a 20 × 20 floor has more than 35 billion of them. One row of the table is enough if you only need the total.

    **The border trap:** in Python, `best[-1][c]` is not an error. It reads the *last* row, which still contains zeros. A program without the check for r > 0 therefore starts every column with a free source and reports a total that is too small. In C++ the same read is undefined behaviour. In Rust, `r - 1` on a `usize` of 0 panics in a debug build. Handle the border in the code, not by luck.

    **Counterexample for the local choice:** the floor above. The cheap 2 leads to 14, and the optimum is 8.

    **Alternative:** pad the table with an extra row and column of "infinity" and set one of them to 0 next to the start. This removes the ifs but adds an index shift.

    **Other tables with two directions:** two words, with one position in each, or an item number and an amount. The picture is the same: rows, columns, and arrows from finished cells.
    """,
    code=_GRID,
    lines=_at(_GRID, {
        "best = [[0] * cols for _": "One new list per row. `[[0] * cols] * rows` would give the same row several times.",
        "options = []": "Start with no source at all. Only real neighbours are added.",
        "if r > 0": "Without this check, r = 0 reads row −1, which in Python is the last row. No crash, only a wrong total.",
        "best[r][c] = cost": "The cheapest arrival plus this tile's price. The start has no source and begins with 0.",
        "r, c = min(steps": "The short-sighted robot. It compares only the next tile and never the consequences.",
        "print(\"cheaper neighbour": "Printed next to the table result, so you see the difference between 14 and 8.",
    }),
    predict=("Change the middle tile from 9 to 0. What is the new best total?",
             "1 + 2 + 0 + 1 + 1 = 5. The route goes right, down, down, right."),
    blanks=_gap(_GRID, ("if r > 0", "When is there a tile above?"),
                ("best[r - 1][c]", "What did it cost to reach the tile above?"),
                ("min(options) if options else 0", "Which arrival is best, and what if there is none?")),
    mistake=(_GRID.replace("""            if r > 0:
                options.append(best[r - 1][c])
            if c > 0:
                options.append(best[r][c - 1])
""", """            options.append(best[r - 1][c])
            options.append(best[r][c - 1])
"""),
             "The first row becomes 1, 2, 9 instead of 1, 3, 12, and the final total is too small. Row −1 is the last row, still full of zeros.",
             "Add a source only if it exists: above when r > 0, left when c > 0."),
    checks=[
        ("The robot may also move diagonally down-right. What changes in the rule?", ["The order of the rows", "A third source, best[r − 1][c − 1]", "Nothing"], 1,
         "That tile is finished before (r, c) in reading order, so it can be used directly."),
        ("Why does this table fail if the robot may also move left and up?", ["The prices become negative", "The table becomes too large", "A tile could need answers that are not computed yet"], 2,
         "With moves in all directions, tiles depend on each other in circles. That needs a shortest-path method."),
        ("You need only the best total, not the route. How much of the table must be kept?", ["One row", "Every row", "Only the last column"], 0,
         "Each tile looks at the row above and at its left neighbour in the same row."),
    ],
    exit="B05-E04", transfer="B05-E19",
    card=("Grid DP in Python: the first row looks too small. What is the first thing to check?",
          "A read of `best[r - 1]` with r = 0. Index −1 is the last row, not an error."),
    prereqs=("B05-L03",),
    glossary={"grid DP": "a table over two positions, filled in an order in which every source is ready"},
)

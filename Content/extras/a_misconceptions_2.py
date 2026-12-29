"""Common wrong beliefs, bands B05 to B13 and engineering."""
misconceptions = []


def wrong(id, skill, claim, code, shows, truth):
    misconceptions.append(dict(id=id, skill=skill, claim=claim, truth=truth, code=code, shows=shows))


wrong("mc-mark-when-taken-out", "bfs-fewest-edges",
      "In a breadth-first search it makes no difference whether I mark a node when I put it into the queue or when I take it out.",
      """
      from collections import deque

      def pushes(mark_early, layers=12):
          # layer i has two nodes, each joined to both nodes of layer i + 1
          queue, seen, count = deque([(0, 0)]), {(0, 0)}, 1
          while queue:
              node = queue.popleft()
              if not mark_early:
                  if node in seen and node != (0, 0):
                      continue
                  seen.add(node)
              layer = node[0]
              if layer == layers:
                  continue
              for nxt in ((layer + 1, 0), (layer + 1, 1)):
                  if nxt not in seen:
                      if mark_early:
                          seen.add(nxt)
                      queue.append(nxt)
                      count += 1
          return count

      print(pushes(True), pushes(False))
      """, "25 47",
      "Between the two moments, other nodes can put the same node in again. The distances still come out right here, but the queue holds copies: one for every edge in the worst case instead of one for every node. "
      "On a dense graph that costs memory and time. If you forget the check when taking out as well, nodes are processed repeatedly and the work can double with every layer. Mark on entry.")

wrong("mc-append-saves-path", "backtracking",
      "`found.append(path)` stores the path as it looks right now.",
      """
      found, path = [], []

      def choose(i):
          if i == 2:
              found.append(path)             # should be path[:]
              return
          for x in (0, 1):
              path.append(x)
              choose(i + 1)
              path.pop()

      choose(0)
      print(found)
      """, "[[], [], [], []]",
      "All four entries are the same list object, and at the end of the search that list is empty again. You stored a reference to a notebook you keep erasing. "
      "Store a copy with `path[:]` or `tuple(path)`. In Rust you would have to write `path.clone()`, because the compiler does not allow a lasting reference to something you keep changing.")

wrong("mc-cache-knows-everything", "dp-linear",
      "Adding `@cache` to a correct recursive function can only make it faster.",
      """
      from functools import cache

      limit = 2

      @cache
      def ways(steps):                       # ways to climb with jumps of 1 to limit
          if steps == 0:
              return 1
          return sum(ways(steps - j) for j in range(1, min(limit, steps) + 1))

      print(ways(4))
      limit = 3
      print(ways(4))
      ways.cache_clear()
      print(ways(4))
      """, "5\n5\n7",
      "The cache looks only at the arguments. The answer also depends on `limit`, which is not one of them, so the second call returns an answer to an old question. "
      "Everything that can change the result belongs in the key: `ways(steps, limit)`. The same mistake appears in web caches and build systems.")

wrong("mc-more-is-always-possible", "search-on-answer",
      "If a goal can be reached in exactly 3 moves, it can also be reached in exactly 4, so I can binary search the number of moves.",
      """
      def places(moves):                     # each move goes one square left or right
          here = {0}
          for _ in range(moves):
              here = {p + d for p in here for d in (1, -1)}
          return here

      print([k for k in range(1, 10) if 3 in places(k)])
      """, "[3, 5, 7, 9]",
      "The answers go yes, no, yes, no. Binary search needs one single change from no to yes. Asking for *at most* k moves would be monotone, because any solution with 3 moves also uses at most 4. "
      "Before you halve anything, give a reason why a yes at k implies a yes at k + 1.")

wrong("mc-caret-is-power", "bit-operations",
      "`2 ^ 3` is 8.",
      """
      print(2 ^ 3, 2 ** 3)
      print(bin(0b10 ^ 0b11))
      """, "1 8\n0b1",
      "In Python, C++ and Rust `^` is exclusive or: each bit of the result is 1 when the two bits differ. 10 and 11 differ only in the last bit, which leaves 1. "
      "Python writes powers as `**`, Rust as `2_i32.pow(3)`. In C++, `1 << 3` gives this power of two in whole numbers, while `std::pow` works with floating point.")

wrong("mc-shift-all-edges", "dijkstra",
      "Dijkstra fails with negative edges, so I add the same amount to every edge, find the shortest path and get the right route.",
      """
      routes = {"A-B-C-D": [1, 1, -2], "A-D": [1]}
      print(min(routes, key=lambda r: sum(routes[r])))
      shifted = {r: [w + 2 for w in ws] for r, ws in routes.items()}
      print(min(shifted, key=lambda r: sum(shifted[r])))
      print({r: sum(ws) for r, ws in shifted.items()})
      """, "A-B-C-D\nA-D\n{'A-B-C-D': 6, 'A-D': 3}",
      "Adding 2 to each edge charges a route with three edges 6 and a route with one edge only 2. The comparison between routes changes. Use Bellman-Ford when edges can be negative, "
      "or Johnson's reweighting, where the added amounts cancel along every route between the same two nodes.")

wrong("mc-capacity-direction", "knapsack",
      "When each item may be used once, the capacity loop can run upwards or downwards.",
      """
      def best(items, room, order):
          value = [0] * (room + 1)
          for weight, gain in items:
              for r in order(range(weight, room + 1)):
                  value[r] = max(value[r], value[r - weight] + gain)
          return value[room]

      items = [(2, 5)]                       # a single item: weight 2, value 5
      print(best(items, 6, list))
      print(best(items, 6, lambda r: list(r)[::-1]))
      """, "15\n5",
      "Going upwards, `value[r - weight]` may already contain this item, so it gets packed three times. Going downwards, it still holds the result without the item. "
      "Upwards is right when every item may be used without limit. The direction is part of the meaning, not a matter of style.")

wrong("mc-divide-after-mod", "combinatorics-mod",
      "To compute 10 / 2 modulo 7, I can take 10 % 7 first and then divide by 2.",
      """
      p = 7
      print(10 // 2 % p)
      print(10 % p // 2)
      print(10 % p * pow(2, -1, p) % p)
      """, "5\n1\n5",
      "Taking a remainder works together with adding, subtracting and multiplying, not with dividing. Multiply by the inverse instead: here 4, because 2 · 4 = 8 leaves 1. "
      "An inverse exists only when the divisor shares no factor with the modulus. `pow(2, -1, p)` raises `ValueError` if there is none.")

wrong("mc-unreachable-is-zero", "knapsack",
      "For the fewest coins that make each amount, I can fill the table with 0 at the start.",
      """
      coins, goal = [4, 6], 9
      for start in (0, float("inf")):
          few = [0] + [start] * goal
          for amount in range(1, goal + 1):
              options = [few[amount - c] + 1 for c in coins if c <= amount]
              if options:
                  few[amount] = min(options)
          print(few[goal])
      """, "1\ninf",
      "With coins of 4 and 6 nobody can pay 9. The zero says that amount 3 costs no coins, and 9 = 6 + 3 inherits the lie. Give impossible states a value that can never win, such as infinity, "
      "and translate it into a message at the end. In C++, choose a large number that still leaves room to add 1.")

wrong("mc-arrow-direction", "topological-dp",
      "If the sauce needs the chopped onion, I draw an arrow from sauce to onion and cook in topological order.",
      """
      from graphlib import TopologicalSorter
      needs = {"sauce": ["onion"], "pasta": ["sauce"], "onion": []}

      arrows = [(task, n) for task in needs for n in needs[task]]    # task -> what it needs
      wrong = TopologicalSorter()
      for a, b in arrows:
          wrong.add(b, a)                    # b comes after a
      print(list(wrong.static_order()))
      print(list(TopologicalSorter(needs).static_order()))
      """, "['pasta', 'sauce', 'onion']\n['onion', 'sauce', 'pasta']",
      "A topological order puts the tail of every arrow before its head. With arrows from a task to what it needs, the finished dish comes first. "
      "Draw the arrow from the thing that must be ready to the thing that waits, or keep your arrows and read the order backwards. Write the meaning of one arrow in words before you build the lists.")

wrong("mc-one-way-reach", "scc-bridges",
      "If I can drive from A to B, then A and B belong to the same strongly connected component.",
      """
      roads = {"A": "B", "B": "C", "C": "B"}  # one-way roads

      def reach(start):
          seen, at = set(), start
          while at not in seen:
              seen.add(at)
              at = roads[at]
          return seen

      for x, y in (("A", "B"), ("B", "C")):
          print(x, y, y in reach(x), x in reach(y))
      """, "A B True False\nB C True True",
      "The definition asks for both directions. From A you get to B and never return, so A is a component of its own. "
      "In a graph with two-way roads the difference vanishes, which is why the habit carries over. Reversing every arrow and searching again is the honest check for the way back.")

wrong("mc-merge-any-summary", "segment-tree",
      "A segment tree can answer the median of a range if each node stores the median of its part.",
      """
      from statistics import median
      left, right = [1, 2, 9], [3, 4, 5]
      also_left = [2, 2, 2]
      print(median(left), median(also_left))
      print(median(left + right), median(also_left + right))
      """, "2 2\n3.5 2.5",
      "Two different left parts have the same median, yet the whole ranges have different ones. So no rule can compute the answer from the two stored medians. "
      "A summary works in a segment tree when the parent can be computed from the children alone, as with sum, minimum or greatest common divisor. Medians need more, such as counts per value.")

wrong("mc-start-over-after-mismatch", "string-borders",
      "When a pattern stops matching, I can set the matched length back to 0 and go on with the next character.",
      """
      def reset_to_zero(text, pat):
          k = 0
          for c in text:
              k = k + 1 if c == pat[k] else int(c == pat[0])
              if k == len(pat):
                  return True
          return False

      print(reset_to_zero("aaab", "aab"), "aab" in "aaab")
      """, "False True",
      "After reading `aa`, the third `a` does not match `b`. Throwing everything away forgets that the last two characters are again a beginning of the pattern. "
      "Fall back to the longest proper beginning of the pattern that is also an ending of what you matched. That length is what the prefix function stores.")

wrong("mc-updates-commute", "lazy-propagation",
      "Two waiting updates on the same block can be applied in either order.",
      """
      add_three = lambda x: x + 3
      set_to_ten = lambda x: 10
      print(set_to_ten(add_three(5)))
      print(add_three(set_to_ten(5)))
      """, "10\n13",
      "Two additions can be swapped. An addition and an assignment cannot. A lazy tag that mixes both must say in which order it applies: an assignment erases the waiting addition, "
      "and a later addition is added to the waiting assignment. Write down how tag B follows tag A as a small formula, then test it on one number.")

wrong("mc-expected-maximum", "expected-value",
      "A die shows 3.5 on average, so the larger of two dice is 3.5 on average as well.",
      """
      from fractions import Fraction
      from itertools import product
      rolls = list(product(range(1, 7), repeat=2))
      print(Fraction(sum(a + b for a, b in rolls), len(rolls)))
      print(Fraction(sum(max(a, b) for a, b in rolls), len(rolls)), round(161 / 36, 2))
      """, "7\n161/36 4.47",
      "Averages may be moved through sums: 3.5 + 3.5 = 7, whether or not the dice influence each other. They may not be moved through a maximum, a square or most other functions. "
      "Taking the larger of two rolls favours high numbers. Compute the average over all outcomes, or find a sum hidden in the quantity.")

wrong("mc-float-on-a-line", "geometry-robust",
      "To test whether three points lie on one line, I compute the cross product and compare it with 0.",
      """
      def cross(p, q, r):
          return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

      print(cross((0.0, 0.0), (0.1, 0.3), (0.2, 0.6)) == 0)
      print(cross((0.0, 0.0), (0.1, 0.3), (0.3, 0.9)) == 0)
      print(cross((0, 0), (1, 3), (3, 9)) == 0)
      """, "True\nFalse\nTrue",
      "The formula is right and the numbers are not: 0.1, 0.3 and 0.9 are already rounded when they are stored. Sometimes the errors cancel, sometimes they do not, so a single passing test means little. "
      "With whole-number coordinates the comparison is exact. In C++ and Rust, check that the products fit in 64 bits.")

wrong("mc-copying-makes-it-quadratic", "amortized-analysis",
      "A growing array that sometimes copies all its elements needs about n² copies for n appends.",
      """
      def copies(n, grow):
          room, used, moved = 1, 0, 0
          for _ in range(n):
              if used == room:
                  moved += used
                  room = grow(room)
              used += 1
          return moved

      n = 100_000
      print("double:", copies(n, lambda r: 2 * r))
      print("add 100:", copies(n, lambda r: r + 100))
      """, "double: 131071\nadd 100: 49951000",
      "If the room doubles, a copy of k elements can happen only after about k / 2 cheap appends, and the total stays below 2n. If the room grows by a fixed amount, the belief is right: the total grows like n². "
      "The growth rule decides, not the fact that copies happen.")

wrong("mc-one-good-pile-wins", "grundy-games",
      "In a game with several piles, I win if there is one pile I could win on its own.",
      """
      from functools import cache

      @cache
      def wins(piles):                       # take 1 or more from one pile; the last take wins
          return any(not wins(tuple(sorted(piles[:i] + (left,) + piles[i + 1:])))
                     for i, p in enumerate(piles) for left in range(p))

      print(wins((3,)), wins((3, 3)), wins((3, 5)))
      """, "True False True",
      "Alone, a pile of 3 is a win. With two piles of 3 the second player copies every move and takes last. Your opponent may answer in another pile, so piles cannot be judged one by one. "
      "Give each pile its Grundy number and combine them with XOR. 3 ⊕ 3 = 0 loses, 3 ⊕ 5 = 6 wins.")

wrong("mc-any-swap-shuffles", "randomized-reasoning",
      "Swapping each position with a random position gives every order the same chance.",
      """
      from collections import Counter
      from itertools import product

      def outcomes(choices):
          c = Counter()
          for picks in product(*choices):
              a = list("abc")
              for i, j in enumerate(picks):
                  a[i], a[j] = a[j], a[i]
              c["".join(a)] += 1
          return sorted(c.values())

      print(outcomes([range(3)] * 3))
      print(outcomes([range(i, 3) for i in range(3)]))
      """, "[4, 4, 4, 5, 5, 5]\n[1, 1, 1, 1, 1, 1]",
      "Three picks among three positions give 27 equally likely runs. They cannot be shared fairly among 6 orders, because 27 is not a multiple of 6. "
      "Pick only from positions i to the end, and there are 3 · 2 · 1 = 6 runs, one for each order. Checking by complete listing beats staring at a random sample.")

wrong("mc-pattern-goes-on", "proof-repair",
      "n · n + n + 17 is prime for n = 0, 1, 2 and every other n I tried up to 15, so it is always prime.",
      """
      def is_prime(m):
          return m > 1 and all(m % d for d in range(2, int(m ** 0.5) + 1))

      values = [n * n + n + 17 for n in range(17)]
      print(sum(is_prime(v) for v in values[:16]), "of the first 16 are prime")
      print(values[16], is_prime(values[16]), 17 * 17)
      """, "16 of the first 16 are prime\n289 False 289",
      "At n = 16 the value is 16 · 17 + 17 = 17 · 17. Sixteen successes were true and still said nothing about the seventeenth. "
      "Look at the formula instead of the list: any n that makes 17 a common factor breaks it. Small cases are for finding a claim. The proof has to cover the rest.")

wrong("mc-plus-one-is-one-step", "step-interleaving",
      "Two workers can both run `count += 1` on a shared counter without a lock, because it is a single step.",
      """
      shared = {"count": 0}

      def worker():
          old = shared["count"]              # read
          yield                              # the other worker may run here
          shared["count"] = old + 1          # write

      a, b = worker(), worker()
      next(a); next(b)                       # both have read 0
      next(a, None); next(b, None)           # both write 1
      print(shared["count"])
      """, "1",
      "Reading, adding and writing are separate steps. If both read 0 before either writes, one of the two increments is lost. This program plays that order by hand, so it goes wrong every time. "
      "With real threads it may go wrong once in a million runs, which is harder to find. Hold a lock from the read to the write.")

wrong("mc-null-equals-null", "relational-constraints",
      "In SQL, `WHERE phone = NULL` finds the rows without a phone number.",
      """
      import sqlite3
      db = sqlite3.connect(":memory:")
      db.execute("CREATE TABLE people (name TEXT, phone TEXT)")
      db.executemany("INSERT INTO people VALUES (?, ?)", [("Ana", "555"), ("Bo", None)])
      print(db.execute("SELECT name FROM people WHERE phone = NULL").fetchall())
      print(db.execute("SELECT name FROM people WHERE phone IS NULL").fetchall())
      print(db.execute("SELECT NULL = NULL").fetchone())
      """, "[]\n[('Bo',)]\n(None,)",
      "NULL means that the value is unknown. Comparing with something unknown gives unknown, not true, and `WHERE` keeps only rows that are true. Write `IS NULL` or `IS NOT NULL`. "
      "The same rule surprises people with `<>`: rows without a phone also vanish from `WHERE phone <> '555'`.")

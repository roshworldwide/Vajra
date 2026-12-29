"""Claims to prove or break, bands B05 to B08."""
claims = []

CHECK = r'''
import sys


def no(message):
    sys.exit(message)


try:
    t = [int(x) for x in sys.stdin.read().split()]
except ValueError:
    no("Use whole numbers only.")
'''


def claim(id, band, holds, says, input_help, candidate, reference, valid, parts, argument, gap, counterexample="", numbers=True):
    claims.append(dict(id=id, band=band, claim=says, holds=holds, input_help=input_help,
                       candidate=candidate.strip("\n") + "\n", reference=reference.strip("\n") + "\n",
                       valid=(CHECK.strip("\n") + "\n" if numbers else "") + valid.strip("\n") + "\n",
                       counterexample=counterexample, parts=parts, argument=argument, gap=gap))


GRAPH = r'''
len(t) >= 2 or no("The first line needs n and m.")
n, m = t[:2]
{size}
len(t) == 2 + {per} * m or no("The number of connections does not match m.")
rows = [t[i:i + {per}] for i in range(2, len(t), {per})]
all(1 <= r[0] <= n and 1 <= r[1] <= n and r[0] != r[1] for r in rows) or no("Each connection joins two different places from 1 to n.")
len({{{key} for r in rows}}) == m or no("Name each connection only once.")
'''


claim("claim-divisible-blocks", "B05", True,
      "The number of blocks of neighbours whose sum is divisible by k equals the number of pairs of equal remainders among the n + 1 prefix sums, the empty prefix included. Negative numbers are allowed.",
      "First line: n and k, both from 1 to 8. Second line: n whole numbers from −20 to 20.",
      r'''
from collections import Counter
n, k = map(int, input().split())
total, rest = 0, Counter([0])
for x in map(int, input().split()):
    total += x
    rest[total % k] += 1
print(sum(c * (c - 1) // 2 for c in rest.values()))
''', r'''
n, k = map(int, input().split())
a = list(map(int, input().split()))
print(sum(sum(a[i:j]) % k == 0 for i in range(n) for j in range(i + 1, n + 1)))
''', r'''
len(t) >= 2 or no("The first line needs n and k.")
1 <= t[0] <= 8 and 1 <= t[1] <= 8 or no("n and k must be from 1 to 8.")
len(t) == 2 + t[0] or no("The count does not match the numbers that follow.")
all(-20 <= x <= 20 for x in t[2:]) or no("Use numbers from -20 to 20.")
''',
      ["Which pair of prefixes belongs to a block, and does each pair belong to exactly one block?", "Why is the empty prefix needed?",
       "What does remainder mean for a negative sum?"],
      """
      Let P₀ = 0 and Pᵢ the sum of the first i numbers. The block from position i + 1 to j has the sum Pⱼ − Pᵢ.

      **Blocks and pairs match one to one.** Every block that is not empty has a unique start and end, which gives a pair i < j from 0 to n. Every such pair gives a block. Blocks that start at the first number use i = 0, the empty prefix.

      **Divisible means equal remainders.** Write Pᵢ = k · q + r and Pⱼ = k · q′ + r′ with remainders from 0 to k − 1. The difference is k(q′ − q) + (r′ − r). It is divisible by k exactly when r′ − r is, and since r′ − r lies between −(k − 1) and k − 1, exactly when r′ = r.

      So the blocks we want are the pairs with equal remainders. A remainder that occurs c times gives c(c − 1) / 2 pairs. Negative sums cause no trouble, as long as the remainder is taken from 0 to k − 1, as Python does.
      """,
      "In C++ and Rust, −3 % 2 is −1. Then −3 and 1 count as different although they belong together. The proof uses remainders from 0 to k − 1, so the program must as well.")

claim("claim-one-big-circle", "B05", False,
      "In a group, everyone holds hands with exactly two others. Then all of them stand in one circle.",
      "First how many people, n from 3 to 8. Then n lines with two numbers, the pairs who hold hands. Everyone must occur exactly twice.",
      r'''
print(1)                       # the number of circles, according to the claim
''', r'''
n = int(input())
hands = {p: [] for p in range(1, n + 1)}
for _ in range(n):
    a, b = map(int, input().split())
    hands[a].append(b)
    hands[b].append(a)
seen, circles = set(), 0
for p in hands:
    if p not in seen:
        circles += 1
        todo = [p]
        while todo:
            q = todo.pop()
            if q not in seen:
                seen.add(q)
                todo += hands[q]
print(circles)
''', r'''
t and 3 <= t[0] <= 8 or no("The first number says how many people there are, from 3 to 8.")
n, p = t[0], t[1:]
len(p) == 2 * n or no("n people with two partners each form exactly n pairs.")
pairs = list(zip(p[::2], p[1::2]))
all(1 <= x <= n for x in p) and all(a != b for a, b in pairs) or no("A pair joins two different people from 1 to n.")
len({frozenset(q) for q in pairs}) == n or no("Name each pair only once.")
all(p.count(x) == 2 for x in range(1, n + 1)) or no("Everyone must hold hands with exactly two others.")
''',
      ["What follows from two hands each, if you start at one person and keep walking?", "Does a statement about each person say anything about the whole group?",
       "What is the smallest circle, and how many people do two of them need?"],
      """
      Six people can form two circles of three. Each of them holds two hands, and yet there is no connection between the circles.

      What follows from the assumption is weaker. Start at any person and always walk on to the partner you did not come from. There are finitely many people, so you meet somebody again. It must be the person you started from, because everybody in between has both hands in use already. So each person belongs to exactly one circle, and the group splits into one or more circles.

      With three, four or five people there is only one circle, since two would need at least six. To get one circle in general, you must also require that the group is connected.
      """,
      "Every walk does come back to its start. The hidden step is that it has passed everybody. Nothing in the assumption says so.",
      "6\n1 2\n1 3\n2 3\n4 5\n4 6\n5 6\n")

claim("claim-many-roads-connect", "B05", True,
      "If n places are joined by more than (n − 1)(n − 2) / 2 roads, never two between the same places, then every place can be reached from every other.",
      "First line: n from 2 to 7 and the number of roads m, more than (n − 1)(n − 2) / 2. Then m lines with two places each.",
      r'''
print("connected")
''', r'''
n, m = map(int, input().split())
near = {v: set() for v in range(1, n + 1)}
for _ in range(m):
    a, b = map(int, input().split())
    near[a].add(b)
    near[b].add(a)
reached, todo = {1}, [1]
while todo:
    for w in near[todo.pop()] - reached:
        reached.add(w)
        todo.append(w)
print("connected" if len(reached) == n else "split")
''', GRAPH.format(size='2 <= n <= 7 or no("n must be from 2 to 7.")\n2 * m > (n - 1) * (n - 2) or no("The claim speaks only about more than (n - 1)(n - 2) / 2 roads.")',
                  per=2, key="frozenset(r)"),
      ["If the network is split, how many roads must be missing at least?", "For which split is that number smallest, and did you prove it?",
       "Is the bound sharp? Can you name a split network with exactly (n − 1)(n − 2) / 2 roads?"],
      """
      Suppose some place cannot be reached from another. Let A be the places that can be reached from the first one, and a their number. Then 1 ≤ a ≤ n − 1, and no road leads from A to the other n − a places.

      So at least a(n − a) of the possible roads are missing. This number is never smaller than n − 1, because a(n − a) − (n − 1) = (a − 1)(n − a − 1), and neither factor is negative.

      There are n(n − 1) / 2 possible roads. A split network therefore has at most n(n − 1) / 2 − (n − 1) = (n − 1)(n − 2) / 2 roads. With more than that, it cannot be split.

      The bound cannot be improved: join n − 1 places in every possible way and leave the last one alone. That is a split network with exactly (n − 1)(n − 2) / 2 roads.
      """,
      "It seems obvious that one lonely place is the cheapest way to split a network. The proof has to rule out all other sizes, which is what the product (a − 1)(n − a − 1) does.")

claim("claim-xor-uses-largest", "B05", False,
      "The largest XOR of two numbers in a list always involves the largest number of the list.",
      "First how many numbers, from 2 to 10, then that many whole numbers from 0 to 1,000.",
      r'''
n = int(input())
a = sorted(map(int, input().split()))
top = a.pop()
print(max(top ^ x for x in a))
''', r'''
from itertools import combinations
n = int(input())
a = list(map(int, input().split()))
print(max(x ^ y for x, y in combinations(a, 2)))
''', r'''
t and 2 <= t[0] <= 10 or no("The first number says how many follow, from 2 to 10.")
len(t) == t[0] + 1 or no("The count does not match the numbers that follow.")
all(0 <= x <= 1000 for x in t[1:]) or no("Use numbers from 0 to 1,000.")
''',
      ["Which bit of the result matters most?", "Which numbers can supply that bit?", "What is true about the best pair, if not this?"],
      """
      Take 1, 2 and 3. The largest number gives 3 ⊕ 1 = 2 and 3 ⊕ 2 = 1. The best pair is 1 ⊕ 2 = 3.

      XOR rewards difference, not size. 3 is 11 in binary and shares a bit with each of the others. 01 and 10 differ in both places.

      What is true: look at the highest bit in which the numbers do not all agree. One group has a 1 there, the other a 0. The best pair takes one number from each group, because only then does the result contain this bit, and it outweighs all lower bits together. The largest number belongs to the first group, but another member of that group may fit better with the lower bits. A binary trie finds the best partner for each number in as many steps as there are bits.
      """,
      "Half of the idea is right: the best pair does take one number from the group of the large ones. The jump from the group to its largest member is the mistake.",
      "3\n1 2 3\n")

claim("claim-routes-as-network", "B06", False,
      "Dijkstra's method, started at place 1, uses one road to reach each other place. Together these roads are the cheapest network that connects all places. On a tie it takes the cheaper last road.",
      "First line: n from 2 to 5 and m. Then m lines `a b cost` with a cost from 1 to 9. All places must be connected.",
      r'''
import heapq
n, m = map(int, input().split())
near = {v: [] for v in range(1, n + 1)}
for _ in range(m):
    a, b, w = map(int, input().split())
    near[a].append((b, w))
    near[b].append((a, w))
heap, done, network = [(0, 0, 1)], set(), 0
while heap:
    dist, last_road, v = heapq.heappop(heap)
    if v not in done:
        done.add(v)
        network += last_road
        for u, w in near[v]:
            heapq.heappush(heap, (dist + w, w, u))
print(network)
''', r'''
from itertools import combinations
n, m = map(int, input().split())
roads = [tuple(map(int, input().split())) for _ in range(m)]


def connects(chosen):
    group = {v: {v} for v in range(1, n + 1)}
    for a, b, w in chosen:
        both = group[a] | group[b]
        for v in both:
            group[v] = both
    return len(group[1]) == n


print(min(sum(w for a, b, w in c) for c in combinations(roads, n - 1) if connects(c)))
''', GRAPH.format(size='2 <= n <= 5 or no("n must be from 2 to 5.")', per=3, key="frozenset(r[:2])") + r'''
all(1 <= r[2] <= 9 for r in rows) or no("A cost is from 1 to 9.")
reached = {1}
for _ in range(n):
    reached |= {x for r in rows if reached & set(r[:2]) for x in r[:2]}
len(reached) == n or no("All places must be connected.")
''',
      ["What does each of the two methods try to make small?", "Is there one road that is cheap for the network and useless for the routes from place 1?",
       "Which comparison would you change to turn one method into the other?"],
      """
      Three places, roads 1–2 and 1–3 of cost 2, road 2–3 of cost 1. The shortest routes from 1 use the two roads of cost 2, a network of cost 4. The cheapest network takes one of them and the road of cost 1, together 3.

      The two questions differ. Dijkstra makes each route from the start as cheap as possible and pays for a road once for every route that uses it. The cheapest network pays for each road once, no matter how long the routes become.

      Prim's method looks almost the same in code. It picks the next place by the cost of the last road alone, while Dijkstra picks it by the cost of the whole route. That one term is the entire difference.
      """,
      "Both results are trees that reach every place, and both are built by always taking the smallest entry from a heap. Similar code is no evidence for equal results.",
      "3 3\n1 2 2\n1 3 2\n2 3 1\n")

claim("claim-drop-expensive", "B06", True,
      "Go through the roads from the most expensive to the cheapest and give up each road whose loss does not split the network. What remains has the lowest possible total cost.",
      "First line: n from 2 to 5 and m. Then m lines `a b cost` with a cost from 1 to 9. All places must be connected.",
      r'''
n, m = map(int, input().split())
roads = [tuple(map(int, input().split())) for _ in range(m)]


def connects(chosen):
    group = {v: {v} for v in range(1, n + 1)}
    for a, b, w in chosen:
        both = group[a] | group[b]
        for v in both:
            group[v] = both
    return len(group[1]) == n


keep = sorted(roads, key=lambda r: -r[2])
for r in keep[:]:
    rest = [x for x in keep if x != r]
    if connects(rest):
        keep = rest
print(sum(w for a, b, w in keep))
''', r'''
from itertools import combinations
n, m = map(int, input().split())
roads = [tuple(map(int, input().split())) for _ in range(m)]


def connects(chosen):
    group = {v: {v} for v in range(1, n + 1)}
    for a, b, w in chosen:
        both = group[a] | group[b]
        for v in both:
            group[v] = both
    return len(group[1]) == n


print(min(sum(w for a, b, w in c) for k in range(1, m + 1)
          for c in combinations(roads, k) if connects(c)))
''', GRAPH.format(size='2 <= n <= 5 or no("n must be from 2 to 5.")', per=3, key="frozenset(r[:2])") + r'''
all(1 <= r[2] <= 9 for r in rows) or no("A cost is from 1 to 9.")
reached = {1}
for _ in range(n):
    reached |= {x for r in rows if reached & set(r[:2]) for x in r[:2]}
len(reached) == n or no("All places must be connected.")
''',
      ["Which statement about the roads still kept stays true after every step?", "If the road you give up belongs to a cheapest network, which road replaces it, and why is it not more expensive?",
       "Can a road that was kept early become unnecessary later?", "Does your argument work when several roads cost the same?"],
      """
      **Invariant:** the kept roads always contain some cheapest network T. At the start all roads are kept, so this is true.

      Suppose we give up the road e. If e is not in T, nothing changes. If e is in T, removing it from T leaves two parts. The kept roads without e still connect everything, so they contain a route between the ends of e. That route starts in one part and ends in the other, so some road f on it joins the two parts.

      **f is not more expensive than e.** Every road that is more expensive than e has been examined already. If it was kept, its loss would have split the network at that time. Since then roads have only been removed, so its loss would split the network now as well. But f lies on a closed tour together with e, so the loss of f splits nothing. Hence f has not been examined yet, and its cost is at most that of e.

      Replace e by f in T. The result is again a tree that connects everything, its cost is not higher, and it consists of kept roads. The invariant holds.

      **End:** every road that is left was necessary when it was examined, and still is. So no closed tour is left. The kept roads connect everything and contain T without any spare road, so they are T.
      """,
      "Two steps are skipped most often: that a kept road stays necessary while others disappear, and that the replacement road f has not been examined yet. Without them nothing limits the cost of f.")

claim("claim-shortest-booking-first", "B06", False,
      "To fit as many bookings as possible into one room, repeatedly take the shortest booking that does not overlap those already taken. Among equally long ones, take the one that ends first.",
      "First how many bookings, from 1 to 8, then a line `s e` for each, with 0 ≤ s < e ≤ 20. The end is not included.",
      r'''
n = int(input())
b = [tuple(map(int, input().split())) for _ in range(n)]
taken = []
for s, e in sorted(b, key=lambda x: (x[1] - x[0], x[1])):
    if all(e <= u or f <= s for u, f in taken):
        taken.append((s, e))
print(len(taken))
''', r'''
from itertools import combinations
n = int(input())
b = sorted(tuple(map(int, input().split())) for _ in range(n))
print(max(k for k in range(n + 1) for c in combinations(b, k)
          if all(x[1] <= y[0] for x, y in zip(c, c[1:]))))
''', r'''
t and 1 <= t[0] <= 8 or no("The first number says how many bookings follow, from 1 to 8.")
len(t) == 1 + 2 * t[0] or no("Each booking needs a start and an end.")
all(0 <= s < e <= 20 for s, e in zip(t[1::2], t[2::2])) or no("Each booking needs 0 <= s < e <= 20.")
''',
      ["How many other bookings can one short booking block?", "Which rule does not have this weakness?", "What would a proof have to show about the first booking that is chosen?"],
      """
      Bookings 0 to 3, 2 to 4 and 3 to 5. The shortest that ends first is 2 to 4. It overlaps both others, so one booking is all we get. Without it, two fit.

      A short booking can lie across the border between two others and block both.

      The rule that works: take the booking that ends first. In any best plan, replace its first booking by the one that ends first of all. It ends no later, so everything after it still fits, and the plan has as many bookings as before. So some best plan starts with this booking. What is left is the same question for the bookings that start after its end, and the argument repeats.

      The shortest-first rule loses at most half: a chosen booking overlaps at most two bookings of a best plan that have not been blocked before, because a third would lie completely inside it and be shorter.
      """,
      "Taking little of the room sounds like leaving much for others. What matters is how early the rest of the room becomes free, not how much of it is used.",
      "3\n0 3\n2 4\n3 5\n")

claim("claim-short-jobs-first", "B06", True,
      "One machine does n jobs one after another. Doing them from the shortest to the longest makes the sum of all finishing times as small as possible.",
      "First how many jobs, from 1 to 7, then their lengths from 1 to 50.",
      r'''
n = int(input())
clock = total = 0
for x in sorted(map(int, input().split())):
    clock += x
    total += clock
print(total)
''', r'''
from itertools import accumulate, permutations
n = int(input())
a = list(map(int, input().split()))
print(min(sum(accumulate(p)) for p in permutations(a)))
''', r'''
t and 1 <= t[0] <= 7 or no("The first number says how many jobs follow, from 1 to 7.")
len(t) == t[0] + 1 or no("The count does not match the lengths that follow.")
all(1 <= x <= 50 for x in t[1:]) or no("Lengths are from 1 to 50.")
''',
      ["What happens to the finishing times when two neighbouring jobs are swapped?", "Why does no better order remain at the end of the swapping?",
       "What about jobs of equal length?"],
      """
      Take any order in which a longer job p stands directly before a shorter one q, and let c be the time when p starts. Their finishing times are c + p and c + p + q. After swapping them they are c + q and c + q + p. All other jobs finish when they did before. The sum falls by p − q, which is more than 0.

      So an order that contains such a pair of neighbours is not the best one. There are only finitely many orders, so a best one exists, and it contains no such pair. An order in which no job is directly followed by a shorter one is sorted from short to long.

      Sorted orders differ only in how equal lengths are arranged, and that does not change the sum. So every sorted order is a best one.

      A second way to see it: the first job is counted n times, the second n − 1 times, and so on. The largest factor should go with the smallest length.
      """,
      "The swap shows that unsorted orders can be improved. To conclude that the sorted one is best, you also need that some best order exists. Here that is clear, because the number of orders is finite.")

claim("claim-roads-to-join-all", "B07", False,
      "In a network of one-way roads, put places that can reach each other into one component. Let a be the number of components that no road enters from outside, and b the number that no road leaves. The fewest new roads that let everybody reach everybody is the larger of a and b.",
      "First line: n from 2 to 4 and m. Then m lines `x y`, a one-way road from x to y.",
      r'''
n, m = map(int, input().split())
roads = [tuple(map(int, input().split())) for _ in range(m)]
reach = {v: {v} for v in range(1, n + 1)}
for _ in range(n):
    for x, y in roads:
        for v in reach:
            if x in reach[v]:
                reach[v].add(y)
comp = {v: min(u for u in reach[v] if v in reach[u]) for v in reach}
entered = {comp[y] for x, y in roads if comp[x] != comp[y]}
left = {comp[x] for x, y in roads if comp[x] != comp[y]}
count = len(set(comp.values()))
print(max(count - len(entered), count - len(left)))
''', r'''
from itertools import combinations, permutations
n, m = map(int, input().split())
roads = {tuple(map(int, input().split())) for _ in range(m)}


def all_reach(rs):
    for start in range(1, n + 1):
        seen, todo = {start}, [start]
        while todo:
            v = todo.pop()
            for x, y in rs:
                if x == v and y not in seen:
                    seen.add(y)
                    todo.append(y)
        if len(seen) < n:
            return False
    return True


free = [r for r in permutations(range(1, n + 1), 2) if r not in roads]
print(next(k for k in range(len(free) + 1) for c in combinations(free, k) if all_reach(roads | set(c))))
''', GRAPH.format(size='2 <= n <= 4 or no("n must be from 2 to 4.")', per=2, key="tuple(r)"),
      ["Why are at least a roads needed, and at least b?", "What do a and b count when there is only one component?", "Does a place without any road count in a, in b, or in both?"],
      """
      Two places with a road in each direction already reach each other. They form one component. No road enters it from outside and none leaves it, so a = b = 1, and the claim asks for one new road. None is needed.

      The lower bound is where it breaks. A component without an entry needs a new road into it, if there is anything outside to come from. With a single component there is no outside.

      The repaired statement: with one component the answer is 0. With two or more it is the larger of a and b. Fewer are not enough, because each new road enters one component and leaves one. That this number always suffices is a known theorem. Its proof pairs components without exit with components without entry in a ring. For up to four places the reference program confirms it by trying all sets of new roads.

      A place without any road is a component of its own that counts in a and in b.
      """,
      "The formula is right for every network that is not finished yet. The finished one is the case people skip, because there seems to be nothing to do.",
      "2 2\n1 2\n2 1\n")

claim("claim-repeated-word", "B07", True,
      "Let b be the length of the longest beginning of a text of length n that is also its ending, not counting the whole text. The text is a shorter one written several times exactly when b > 0 and n is divisible by n − b.",
      "One line with 1 to 20 small letters, such as abaaba.",
      r'''
s = input().strip()
n = len(s)
fall = [0] * n                 # longest beginning = ending, for each prefix
for i in range(1, n):
    k = fall[i - 1]
    while k and s[i] != s[k]:
        k = fall[k - 1]
    fall[i] = k + (s[i] == s[k])
b = fall[-1]
print("yes" if b > 0 and n % (n - b) == 0 else "no")
''', r'''
s = input().strip()
n = len(s)
print("yes" if any(n % d == 0 and s[:d] * (n // d) == s for d in range(1, n)) else "no")
''', r'''
import sys
s = sys.stdin.read().strip()
if not 1 <= len(s) <= 20 or not all("a" <= c <= "z" for c in s):
    sys.exit("Use 1 to 20 small letters from a to z.")
''',
      ["What does a common beginning and ending of length b say about the letters at distance n − b?", "If the text is repeated, why can the longest one not give a distance that fails to divide n?",
       "Where do you use that the word occurs at least twice?"],
      """
      Call p a period of s if s[i] = s[i + p] whenever both places exist. A beginning of length b is also the ending exactly when n − b is a period. So p = n − b is the smallest period, because b is the longest.

      **If b > 0 and p divides n,** then p < n, and every block of p letters equals the one before it. The text is its first p letters written n / p ≥ 2 times.

      **If the text is a word of length d written k ≥ 2 times,** then d is a period, so p ≤ d and p + d ≤ 2d ≤ n. We show that p divides d.

      If p < d, then d − p is a period as well: take places i and i + d − p, both in the text. If i ≥ p, go back p and forward d. If i < p, then i + d < p + d ≤ n, so go forward d and back p. Each step lands on an equal letter. The two numbers p and d − p again add up to at most n, so the step can be repeated, always taking the smaller from the larger. This is Euclid's method, and it ends at the greatest common divisor g of p and d. So g is a period. It is at most p, and p is the smallest period, so g = p, and p divides d.

      Since d divides n, p divides n. And b = n − p ≥ n − d > 0.
      """,
      "The first direction is easy and is often presented as the whole proof. In the other direction one has to exclude that the longest overlap gives a period that is smaller than the word and does not fit into it.",
      numbers=False)

claim("claim-meeting-point", "B07", True,
      "In a rooted tree, take three nodes and the lowest common ancestor of each two of them. The deepest of the three ancestors is the node with the smallest total distance to the three nodes, and no other node is as good.",
      "First line: n from 1 to 8. Second line: the parents of the nodes 2 to n, each smaller than the node itself. Leave it empty for n = 1. Third line: three nodes, repeats allowed.",
      r'''
import sys
t = list(map(int, sys.stdin.read().split()))
n = t[0]
parent = dict(zip(range(2, n + 1), t[1:n]))
a, b, c = t[n:n + 3]


def line(v):                    # v and all its ancestors, the root last
    out = [v]
    while v != 1:
        v = parent[v]
        out.append(v)
    return out


def ancestor(u, v):
    above = set(line(v))
    return next(w for w in line(u) if w in above)


print(max((ancestor(a, b), ancestor(a, c), ancestor(b, c)), key=lambda v: len(line(v))))
''', r'''
import sys
t = list(map(int, sys.stdin.read().split()))
n = t[0]
near = {v: [] for v in range(1, n + 1)}
for v, p in enumerate(t[1:n], start=2):
    near[v].append(p)
    near[p].append(v)
total = {v: 0 for v in near}
for start in t[n:n + 3]:
    dist, todo = {start: 0}, [start]
    for v in todo:
        for w in near[v]:
            if w not in dist:
                dist[w] = dist[v] + 1
                todo.append(w)
    for v in total:
        total[v] += dist[v]
best = min(total.values())
print(*[v for v in total if total[v] == best])
''', r'''
t and 1 <= t[0] <= 8 or no("n must be from 1 to 8.")
n = t[0]
len(t) == n + 3 or no("Give n, then n - 1 parents, then three nodes.")
all(1 <= p < v for v, p in enumerate(t[1:n], start=2)) or no("Each parent must be smaller than its child and at least 1.")
all(1 <= v <= n for v in t[n:]) or no("The three nodes must be from 1 to n.")
''',
      ["Why does the deepest ancestor lie on all three paths between the nodes?", "How do you get a lower bound for the total distance of any node?",
       "Why can two different nodes not both reach that bound?", "What if two or all three nodes are the same?"],
      """
      Let x be the deepest of the three ancestors, and name the nodes so that x belongs to a and b.

      **x lies on all three paths.** It lies on the path from a to b. If c is outside the part of the tree below x, the paths from a and from b to c must leave that part through x. If c is inside, then the ancestor of a and c is also inside, so it is x or deeper. Deeper is impossible, since x is the deepest. So it is x, and x lies on the path from a to c. The same holds for b and c.

      **Lower bound.** For any node v, the way from a over v to b is at least as long as the direct path, and the same holds for the other pairs. Adding the three statements gives 2 · (total distance of v) ≥ ab + ac + bc. For x each of the three is an equality, so x reaches the bound.

      **Only x.** A node v that reaches the bound lies on all three paths, as x does. Suppose v ≠ x. Remove the first connection on the path from x to v. The tree falls into two parts, and each of the three paths, containing both x and v, uses this connection. So a and b are in different parts, a and c as well, and b and c too. Three nodes cannot be in pairwise different parts when there are only two.

      Equal nodes need no special treatment. A path from a node to itself has length 0 and consists of that node.
      """,
      "Many arguments show that x lies on the path from a to b and stop. The other two paths need the assumption that x is the deepest, which is used only in the case where c lies below x.")

claim("claim-equal-choices", "B08", True,
      "There are n workers and n jobs. Every worker can do exactly k of the jobs, every job can be done by exactly k workers, and k ≥ 1. Then all jobs can be done at the same time, one worker for each.",
      "First line: n from 1 to 6 and k. Then n lines, one for each worker, with the k jobs that worker can do, numbered 1 to n.",
      r'''
n, k = map(int, input().split())
print(n)                       # jobs done at the same time, according to the claim
''', r'''
from itertools import permutations
n, k = map(int, input().split())
can = [set(map(int, input().split())) for _ in range(n)]
print(max(sum(job in can[w] for w, job in enumerate(p)) for p in permutations(range(1, n + 1))))
''', r'''
len(t) >= 2 and 1 <= t[0] <= 6 and 1 <= t[1] <= t[0] or no("The first line needs n from 1 to 6 and k from 1 to n.")
n, k = t[:2]
len(t) == 2 + n * k or no("Each of the n workers needs exactly k jobs.")
rows = [t[2 + i * k:2 + (i + 1) * k] for i in range(n)]
all(1 <= x <= n for x in t[2:]) or no("Jobs are numbered from 1 to n.")
all(len(set(r)) == k for r in rows) or no("Name each job only once for a worker.")
all(t[2:].count(j) == k for j in range(1, n + 1)) or no("Every job must be named by exactly k workers.")
''',
      ["What do you count in two ways?", "Suppose a worker is left over in the best assignment. Which workers and jobs can you reach by swapping?",
       "Where is k ≥ 1 needed?"],
      """
      Take an assignment with as many jobs as possible, and suppose a worker w is left over.

      Let A be the smallest group of workers with w in it such that: if a worker in A can do a job, and that job is assigned to somebody, then this somebody is in A as well. Let J be all jobs that workers in A can do.

      **Every job in J is assigned.** Otherwise there is a chain from w: w could take a job from someone, that person another job, and so on, until one takes the free job. Everybody moving along the chain gives one assignment more, which contradicts our choice.

      **So A has one member more than J.** Each job in J belongs to a worker of A, and different jobs belong to different workers. Every worker of A other than w was included because of such a job. Only w has none. So |A| = |J| + 1.

      **Count the pairs of a worker in A and a job that worker can do.** Seen from the workers there are exactly k · |A|. Seen from the jobs, all these pairs lie in J, and each job allows k workers, so there are at most k · |J|. Hence k · |A| ≤ k · |J|, and since k ≥ 1, |A| ≤ |J|. This contradicts |A| = |J| + 1.

      So no worker is left over, and n workers do n jobs.
      """,
      "A usual shortcut is to give each worker a free job in turn, because everybody has k choices. The last ones may find all their jobs taken. The argument has to allow earlier choices to change.")

claim("claim-digit-mirror", "B08", True,
      "Among the numbers from 0 to 10ᵏ − 1 there are as many with digit sum s as with digit sum 9k − s.",
      "Two whole numbers k and s on one line, k from 1 to 4 and s from 0 to 9k.",
      r'''
k, s = map(int, input().split())
ways = [1] + [0] * (9 * k)             # ways[t]: digit rows with sum t so far
for _ in range(k):
    ways = [sum(ways[max(0, t - 9):t + 1]) for t in range(9 * k + 1)]
print(ways[9 * k - s])
''', r'''
k, s = map(int, input().split())
print(sum(sum(map(int, str(x))) == s for x in range(10 ** k)))
''', r'''
len(t) == 2 or no("Give two numbers.")
1 <= t[0] <= 4 or no("k must be from 1 to 4.")
0 <= t[1] <= 9 * t[0] or no("s must be from 0 to 9k.")
''',
      ["Which rule turns a number of one kind into one of the other?", "How do you deal with numbers that have fewer than k digits?",
       "Why do no two numbers go to the same partner?"],
      """
      Write every number with exactly k digits, with zeros in front if necessary. That does not change the digit sum, and each row of k digits stands for exactly one number from 0 to 10ᵏ − 1.

      Replace each digit d by 9 − d. The new row has k digits again, and its sum is 9k minus the old sum. So every number with digit sum s goes to a number with digit sum 9k − s.

      Doing it twice brings back the original, because 9 − (9 − d) = d. So the rule can be undone. Different numbers go to different partners, and every number with digit sum 9k − s is the partner of one with digit sum s. The two groups are equally large.

      In terms of numbers, x goes to 10ᵏ − 1 − x. For k = 2, 07 with sum 7 goes to 92 with sum 11 = 18 − 7.
      """,
      "Without the zeros in front, 7 would go to 2, and the sum would be 2 and not 11. Fixing the number of digits is a small step, and the proof is wrong without it.")

claim("claim-cheapest-neighbours", "B08", False,
      "Piles stand in a row. Merging two neighbouring piles costs their total size. Always merging the two neighbours with the smallest total, the leftmost on a tie, makes one pile at the lowest total cost.",
      "First how many piles, from 1 to 8, then their sizes from 1 to 50.",
      r'''
n = int(input())
a = list(map(int, input().split()))
cost = 0
while len(a) > 1:
    i = min(range(len(a) - 1), key=lambda i: a[i] + a[i + 1])
    a[i:i + 2] = [a[i] + a[i + 1]]
    cost += a[i]
print(cost)
''', r'''
from functools import cache
n = int(input())
a = tuple(map(int, input().split()))


@cache
def best(l, r):                 # cheapest way to merge piles l to r - 1
    if r - l == 1:
        return 0
    return sum(a[l:r]) + min(best(l, m) + best(m, r) for m in range(l + 1, r))


print(best(0, n))
''', r'''
t and 1 <= t[0] <= 8 or no("The first number says how many piles follow, from 1 to 8.")
len(t) == t[0] + 1 or no("The count does not match the sizes that follow.")
all(1 <= x <= 50 for x in t[1:]) or no("Sizes are from 1 to 50.")
''',
      ["Which piles does an early merge separate from each other?", "The same rule is right if any two piles may be merged. Which step of that proof needs the freedom?",
       "Does your counterexample depend on a tie?"],
      """
      With 2 2 1 2, the rule merges 2 and 1 first. The row is 2 3 2, and the last two merges cost 5 and 7, together 3 + 5 + 7 = 15. Merging the left pair and the right pair costs 4 + 3 + 7 = 14.

      The tie is not to blame. In 3 3 2 4 the smallest total is unique, 3 + 2 = 5. The rule leads to 5 + 8 + 12 = 25, while two pairs cost 6 + 6 + 12 = 24.

      A small pile in the middle is attractive to both sides. Using it for one side leaves the other neighbour without a cheap partner, and in a row partners cannot be chosen freely.

      If any two piles may be merged, taking the two smallest is right. Its proof swaps the two smallest piles into the deepest place of a best plan. In a row this swap is not allowed. Here one solves all sections of the row instead, from short to long, and tries every place for the last merge.
      """,
      "A rule often comes with a proof for a neighbouring problem. The word neighbours removes exactly the freedom that proof needs.",
      "4\n2 2 1 2\n")

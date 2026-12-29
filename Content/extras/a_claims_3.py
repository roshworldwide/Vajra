"""Claims to prove or break, bands B09 to B12."""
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


claim("claim-walk-to-centre", "B09", True,
      "Start at any place of a tree with n places. While some part beyond a neighbour has more than n / 2 places, step into it. The walk ends, and removing the place where it ends leaves a largest part that is as small as it can be for any place.",
      "First line: n from 1 to 9. Second line: for each place from 2 to n a smaller place it is joined to. Leave it empty for n = 1.",
      r'''
import sys
t = list(map(int, sys.stdin.read().split()))
n = t[0]
near = {v: [] for v in range(1, n + 1)}
for v, p in enumerate(t[1:], start=2):
    near[v].append(p)
    near[p].append(v)


def size(v, came_from):
    return 1 + sum(size(w, v) for w in near[v] if w != came_from)


v = 1
while True:
    parts = {w: size(w, v) for w in near[v]}
    big = [w for w in parts if 2 * parts[w] > n]
    if not big:
        break
    v = big[0]
print(max(parts.values(), default=0))
''', r'''
import sys
t = list(map(int, sys.stdin.read().split()))
n = t[0]
roads = list(enumerate(t[1:], start=2))


def largest_part(gone):
    left, largest = set(range(1, n + 1)) - {gone}, 0
    while left:
        part = {left.pop()}
        for _ in range(n):
            for a, b in roads:
                if gone not in (a, b) and part & {a, b}:
                    part |= {a, b}
        left -= part
        largest = max(largest, len(part))
    return largest


print(min(largest_part(v) for v in range(1, n + 1)))
''', r'''
t and 1 <= t[0] <= 9 or no("n must be from 1 to 9.")
len(t) == t[0] or no("Give n and then n - 1 smaller places.")
all(1 <= p < v for v, p in enumerate(t[1:], start=2)) or no("Each place must be joined to a smaller one, at least 1.")
''',
      ["Can the walk step back to where it came from?", "Why does it end, even though nobody counts the steps?",
       "How do you compare the final place with every other place?", "Can there be two neighbours to choose from?"],
      """
      **At most one choice.** Two parts with more than n / 2 places each would have more than n places together.

      **The walk ends.** Suppose it steps from v to u, because the part beyond u has more than n / 2 places. Seen from u, the part that contains v has fewer than n / 2. So the walk never steps back over the same road. In a tree, a walk that never turns back never visits a place twice, and there are only n places.

      **The end is best.** At the final place v every part has at most n / 2 places. Take any other place u. It lies in one of these parts, say P. Removing u leaves v and everything outside P in one piece, because v and the other parts are still connected through v. That piece has at least n − |P| ≥ n / 2 places. So the largest part for u has at least n / 2 places, and the largest part for v has at most n / 2.

      This is why splitting a tree at such a place again and again needs only about log₂ n rounds.
      """,
      "Two things are usually asserted without a word: that the walk cannot run back and forth between two places, and that the final place is as good as every other one, not only good enough.")

claim("claim-own-name", "B09", True,
      "n people put their names into a hat, and each draws one. On average exactly one person draws their own name, whatever n is.",
      "One whole number n from 1 to 8.",
      r'''
n = int(input())
print(1)
''', r'''
from fractions import Fraction
from itertools import permutations
n = int(input())
draws = list(permutations(range(n)))
hits = sum(sum(name == who for who, name in enumerate(d)) for d in draws)
print(Fraction(hits, len(draws)))
''', r'''
len(t) == 1 and 1 <= t[0] <= 8 or no("Give one number from 1 to 8.")
''',
      ["What is the chance that one particular person draws their own name?", "May you add the chances, although the draws influence each other?",
       "Does the answer for n = 1 and n = 2 agree with counting?"],
      """
      Number the people 1 to n, and let Xᵢ be 1 if person i draws their own name and 0 otherwise. The number of hits is X₁ + … + Xₙ.

      **One person.** All n! ways to hand out the names are equally likely. Person i holds their own name in (n − 1)! of them, since the other names can be handed out freely. So the chance is (n − 1)! / n! = 1 / n, and this is also the average of Xᵢ.

      **Adding.** The average of a sum is the sum of the averages. To see it here, write a table with one row for each way of handing out and one column for each person. Adding all entries by rows or by columns gives the same total. Nothing about independence is needed.

      The result is n · 1 / n = 1.

      For n = 2 the two ways have 2 hits and 0 hits, which is 1 on average, although 1 hit never happens.
      """,
      "The draws do depend on each other: if everyone else has their own name, so has the last person. Many hesitate or multiply chances at this point. Averages may be added without any such condition.")

claim("claim-left-turns-convex", "B09", False,
      "A closed walk with straight sides that turns left at every corner is the border of a convex shape.",
      "First how many corners, from 3 to 7. Then one line `x y` for each corner in walking order, whole numbers from 0 to 20. Every corner must be a left turn.",
      r'''
print("convex")                # the claim, since every corner is a left turn
''', r'''
n = int(input())
p = [tuple(map(int, input().split())) for _ in range(n)]


def side(a, b, c):              # positive if c lies to the left of the line from a to b
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


ok = all(side(p[i], p[(i + 1) % n], p[j]) > 0
         for i in range(n) for j in range(n) if j not in (i, (i + 1) % n))
print("convex" if ok else "not convex")
''', r'''
t and 3 <= t[0] <= 7 or no("The first number says how many corners follow, from 3 to 7.")
n = t[0]
len(t) == 1 + 2 * n or no("Each corner needs x and y.")
all(0 <= x <= 20 for x in t[1:]) or no("Use whole numbers from 0 to 20.")
p = list(zip(t[1::2], t[2::2]))
for i in range(n):
    a, b, c = p[i], p[(i + 1) % n], p[(i + 2) % n]
    if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) <= 0:
        no(f"Corner {(i + 1) % n + 1} is not a left turn.")
''',
      ["How often does your walker turn around completely on the way?", "What does a five-pointed star do at its corners?",
       "Which additional condition makes the claim true?"],
      """
      Draw a five-pointed star without lifting the pen, for example through 0 0, 2 1, 0 1, 2 0 and 1 2. At each point you turn left, and yet the line crosses itself.

      The corners say how sharply you turn, not how often you go round. On a convex border the turns add up to one full turn, 360 degrees. In the star they add up to two full turns.

      Each turn is less than 180 degrees, and the total is a whole number of full turns. With three or four corners the total is below 720 degrees, so it must be 360, and the claim holds. From five corners on, 720 degrees are possible.

      The repaired statement: if all turns go left and together make one full turn, the shape is convex. For a program it is easier to check that every corner lies to the left of every side, or that the turns are left and no two sides cross.
      """,
      "The test with neighbouring corners is local. That it settles a property of the whole shape needs a reason, and the reason has to mention how often the walk goes round.",
      "5\n0 0\n2 1\n0 1\n2 0\n1 2\n")

claim("claim-binary-flips", "B10", True,
      "Counting from 0 to n in binary, one step at a time, changes exactly 2n − (number of ones in n) digits in total.",
      "One whole number n from 0 to 5,000.",
      r'''
n = int(input())
print(2 * n - bin(n).count("1"))
''', r'''
n = int(input())
print(sum(bin(x ^ (x + 1)).count("1") for x in range(n)))
''', r'''
len(t) == 1 and 0 <= t[0] <= 5000 or no("Give one number from 0 to 5,000.")
''',
      ["How often does the last digit change? And the one before it?", "How do you add up numbers that are rounded down?",
       "What does the result say about the average cost of one step, and about the most expensive step?"],
      """
      Number the digits from the right, starting with 0. Digit i changes each time the count passes a multiple of 2ⁱ. Between 0 and n that happens ⌊n / 2ⁱ⌋ times. The total is the sum of ⌊n / 2ⁱ⌋ over all i ≥ 0.

      Write n as a sum of different powers of two, n = 2ᵃ + 2ᵇ + … , one for each 1 in its binary form. Dividing by 2ⁱ and rounding down cuts off the lowest i digits. So the power 2ᵃ contributes 2ᵃ⁻ⁱ for i ≤ a and nothing after that, and the rounding never mixes two powers.

      Over all i, the power 2ᵃ contributes 2ᵃ + 2ᵃ⁻¹ + … + 1 = 2 · 2ᵃ − 1. Adding this for all powers gives 2n minus the number of powers, which is the number of ones in n.

      So n steps cost less than 2n changes. One single step can change many digits, for example 0111 to 1000, but such steps are rare enough that the average stays below 2.
      """,
      "Estimating every step by the longest possible one gives n · log₂ n, which is far too much. And replacing ⌊n / 2ⁱ⌋ by n / 2ⁱ gives only a bound, not the exact number in the claim.")

claim("claim-start-comes-back", "B10", False,
      "A sequence starts with 0, 1. Each next number is (a · last + b · the one before) mod m. There are only m² different pairs of neighbours, so the pair 0, 1 must come back.",
      "Three whole numbers a, b and m on one line, a and b from 1 to 20, m from 2 to 20.",
      r'''
print("comes back")
''', r'''
a, b, m = map(int, input().split())
x, y = 0, 1
for _ in range(m * m):
    x, y = y, (a * y + b * x) % m
    if (x, y) == (0, 1):
        print("comes back")
        break
else:
    print("never comes back")
''', r'''
len(t) == 3 or no("Give three numbers.")
1 <= t[0] <= 20 and 1 <= t[1] <= 20 or no("a and b must be from 1 to 20.")
2 <= t[2] <= 20 or no("m must be from 2 to 20.")
''',
      ["Which pair must come back, according to the counting argument?", "When can you compute the previous pair from the current one?",
       "For which b and m is the claim right?"],
      """
      With a = 1, b = 2 and m = 2 the sequence is 0, 1, 1, 1, 1, … . The pair 0, 1 never returns.

      There are only m² pairs, so *some* pair must occur twice, and from then on the sequence repeats. The first pair to be repeated need not be the starting one. The path can look like a 6: a tail that leads into a circle.

      The start lies on the circle if every pair has only one possible predecessor. From the pair (y, z) we know z = a · y + b · x mod m, and want x. That is possible exactly when b can be divided out modulo m, so when b and m share no factor greater than 1. Then two different pairs never lead to the same pair, the path cannot run into itself from the side, and the first repeated pair is 0, 1.

      For the sequence with a = b = 1 this is always the case.
      """,
      "The pigeonhole argument is correct and proves less than it seems to. It guarantees a repetition, not a repetition of the beginning. For that the step must be reversible.",
      "1 2 2\n")

claim("claim-different-pieces", "B10", False,
      "To count the different pieces (blocks of neighbouring letters) of a text of length n, take n(n + 1) / 2 and subtract, for each two endings of the text that start at neighbouring places, the length of their common beginning.",
      "One line with 1 to 12 small letters.",
      r'''
s = input().strip()
n = len(s)


def common(u, v):
    k = 0
    while k < min(len(u), len(v)) and u[k] == v[k]:
        k += 1
    return k


endings = [s[i:] for i in range(n)]
print(n * (n + 1) // 2 - sum(common(u, v) for u, v in zip(endings, endings[1:])))
''', r'''
s = input().strip()
n = len(s)
print(len({s[i:j] for i in range(n) for j in range(i + 1, n + 1)}))
''', r'''
import sys
s = sys.stdin.read().strip()
if not 1 <= len(s) <= 12 or not all("a" <= c <= "z" for c in s):
    sys.exit("Use 1 to 12 small letters from a to z.")
''',
      ["Which pieces does an ending contribute as its beginnings?", "In which order must the endings stand so that every repeated piece is noticed?",
       "Where does the text aba count something twice?"],
      """
      In aba the endings are aba, ba and a. No two neighbours in this order begin alike, so the claim counts 6 pieces. But the piece a occurs at both ends, and there are only 5 different ones: a, b, ab, ba, aba.

      Every piece is the beginning of some ending, so n(n + 1) / 2 counts all of them with repeats. A piece that occurs several times is the beginning of several endings. To notice that, these endings have to stand next to each other.

      Sorting the endings alphabetically does exactly this. All endings that begin with the same piece then form one block, because everything between two texts with a common beginning has that beginning as well. An ending adds as many new pieces as its length minus what it shares with the ending before it in this order.

      So the formula is right with the endings in alphabetical order. For aba these are a, aba, ba, with common beginnings of length 1 and 0, and 6 − 1 = 5.
      """,
      "The formula is remembered, the word sorted is lost. Texts such as aaa hide the mistake, because there both orders place similar endings side by side.",
      "aba\n", numbers=False)

claim("claim-last-loses", "B11", False,
      "In a game with several piles, a move takes one or more objects from one pile. If the player who takes the last object loses, the player to move wins exactly when the XOR of the pile sizes is not 0.",
      "First how many piles, from 1 to 4, then their sizes from 1 to 6.",
      r'''
from functools import reduce
from operator import xor
n = int(input())
piles = map(int, input().split())
print("first" if reduce(xor, piles) != 0 else "second")
''', r'''
from functools import cache
n = int(input())


@cache
def wins(piles):                # may the player to move force a win?
    if not any(piles):
        return True             # the other player has just taken the last object
    return any(not wins(tuple(sorted(piles[:i] + (left,) + piles[i + 1:])))
               for i, p in enumerate(piles) for left in range(p))


print("first" if wins(tuple(sorted(map(int, input().split())))) else "second")
''', r'''
t and 1 <= t[0] <= 4 or no("The first number says how many piles follow, from 1 to 4.")
len(t) == t[0] + 1 or no("The count does not match the sizes that follow.")
all(1 <= x <= 6 for x in t[1:]) or no("Pile sizes are from 1 to 6.")
''',
      ["What is the outcome when all piles have size 1?", "For which positions does the XOR rule survive?", "What does the winner do at the moment when only one larger pile is left?"],
      """
      One pile with one object: the XOR is 1, so the claim promises a win. But the only move takes the last object and loses.

      The rule belongs to the game in which the last object wins. Turning the goal around changes the end of the game, and the end is where the reasoning starts.

      The true rule has two parts. **If all piles have size 1,** the players only take turns, and the player to move wins exactly when the number of piles is even. That is the opposite of the XOR rule. **If some pile is larger,** the XOR rule is right again.

      Why: suppose exactly one pile is larger than 1. The XOR is then not 0, and the player to move can shrink this pile to 1 or to 0 and so choose whether an odd number of single objects remains. They leave an odd number and win. Suppose two or more piles are larger. If the XOR is 0, every move makes it different from 0 and leaves at least one larger pile, which is good for the opponent. If it is not 0, some move makes it 0. After that move there is no larger pile, or at least two of them, since a single larger pile never gives XOR 0. No larger pile cannot remain, because one move changes only one pile. So the opponent faces two or more larger piles with XOR 0, and the pattern repeats with fewer objects.
      """,
      "People test with piles such as 3 and 5, where the rule works, and conclude that turning the goal around does not matter. The exception sits in the smallest positions.",
      "1\n1\n")

claim("claim-zero-xor-selections", "B11", True,
      "Go through n numbers and keep each one that is not the XOR of some numbers kept before it. If r numbers are kept, then exactly 2ⁿ⁻ʳ selections, the empty one included, have XOR 0.",
      "First how many numbers, from 1 to 10, then that many whole numbers from 0 to 63.",
      r'''
n = int(input())
basis = []
for x in map(int, input().split()):
    for b in basis:
        x = min(x, x ^ b)       # remove the leading bit of b if x has it
    if x:
        basis.append(x)
        basis.sort(reverse=True)
print(2 ** (n - len(basis)))
''', r'''
from itertools import product
n = int(input())
a = list(map(int, input().split()))
count = 0
for take in product([False, True], repeat=n):
    total = 0
    for x, t in zip(a, take):
        if t:
            total ^= x
    count += total == 0
print(count)
''', r'''
t and 1 <= t[0] <= 10 or no("The first number says how many follow, from 1 to 10.")
len(t) == t[0] + 1 or no("The count does not match the numbers that follow.")
all(0 <= x <= 63 for x in t[1:]) or no("Use numbers from 0 to 63.")
''',
      ["Can two different selections of kept numbers have the same XOR?", "How many ways are there to complete a selection of the numbers that were not kept?",
       "What about a 0 in the list, or the same number twice?"],
      """
      Call the r numbers that are kept K and the other n − r numbers O. The XOR of no numbers is 0.

      **Different selections from K have different XOR.** Suppose two of them agree. Cancel what they share. The XOR of the remaining numbers, at least one, is 0. The last of them that was kept would then be the XOR of the earlier ones, and it would not have been kept.

      **Every number in O is the XOR of some numbers in K.** That is why it was not kept. So the XOR of any selection from O is also the XOR of a selection from K: combine the parts and cancel what occurs twice.

      **Counting.** Take any selection from O and let y be its XOR. To reach a total of 0, the numbers chosen from K must have XOR y as well. There is at least one such choice by the second point and at most one by the first. So each of the 2ⁿ⁻ʳ selections from O can be completed in exactly one way.

      A 0 is the XOR of no numbers and is never kept. A repeated number is the XOR of its first copy. Both belong to O and need no special treatment.
      """,
      "The count needs exactly one completion. Showing that there is one is the easier half. That there is no second one uses why the numbers in K were kept.")

claim("claim-cheapest-pair-first", "B11", False,
      "There are n workers, n jobs and a cost for each pair. Repeatedly giving the cheapest free pair to each other leads to the lowest total cost. On a tie, take the first pair in reading order.",
      "First n from 1 to 4. Then n lines with n costs from 1 to 20, one line for each worker.",
      r'''
n = int(input())
cost = [list(map(int, input().split())) for _ in range(n)]
workers, jobs, total = set(range(n)), set(range(n)), 0
while workers:
    c, w, j = min((cost[w][j], w, j) for w in workers for j in jobs)
    total += c
    workers.remove(w)
    jobs.remove(j)
print(total)
''', r'''
from itertools import permutations
n = int(input())
cost = [list(map(int, input().split())) for _ in range(n)]
print(min(sum(cost[w][j] for w, j in enumerate(p)) for p in permutations(range(n))))
''', r'''
t and 1 <= t[0] <= 4 or no("The first number is n, from 1 to 4.")
len(t) == 1 + t[0] ** 2 or no("Give n lines with n costs each.")
all(1 <= x <= 20 for x in t[1:]) or no("Costs are from 1 to 20.")
''',
      ["What does the first choice force the last worker to do?", "How would a method have to correct an earlier choice?",
       "Does your counterexample still work without equal costs?"],
      """
      Costs 1 1 for the first worker and 1 2 for the second. The first pair in reading order costs 1 and leaves the pair with cost 2, together 3. The other way costs 1 + 1 = 2.

      Equal costs are not needed. With 1 2 and 3 5, the cheapest pair costs 1 and forces the 5, together 6. The other way costs 2 + 3 = 5. The gap can be as large as you like: replace the 5 by 20.

      A cheap pair uses up a worker and a job, and the bill for that comes at the end. What counts is not the cost itself but what it costs compared with the alternatives.

      A right method must be able to take a decision back. In a flow network this is done by backward edges: a unit may be sent back over a pair already chosen, which refunds its cost. As long as some route through forward and backward edges connects a free worker with a free job, the cheapest such route is used. After n rounds the assignment is the cheapest one.
      """,
      "The method is right for choosing connections in a cheapest spanning network, and it feels like the same situation. There a rejected road can always be replaced. Here a used worker is gone.",
      "2\n1 1\n1 2\n")

claim("claim-strangers-and-watchers", "B11", True,
      "In a group of n people, some pairs know each other. The largest set in which no two know each other, and the smallest set that contains at least one person of every pair who do, together have exactly n members.",
      "First line: n from 1 to 7 and the number of pairs m. Then m lines with two people each.",
      r'''
from itertools import combinations
n, m = map(int, input().split())
pairs = [tuple(map(int, input().split())) for _ in range(m)]
people = range(1, n + 1)
smallest = next(k for k in range(n + 1) for c in combinations(people, k)
                if all(a in c or b in c for a, b in pairs))
print(n - smallest)
''', r'''
from itertools import combinations
n, m = map(int, input().split())
pairs = [tuple(map(int, input().split())) for _ in range(m)]
people = range(1, n + 1)
print(max(k for k in range(n + 1) for c in combinations(people, k)
          if not any(a in c and b in c for a, b in pairs)))
''', r'''
len(t) >= 2 or no("The first line needs n and m.")
n, m = t[:2]
1 <= n <= 7 or no("n must be from 1 to 7.")
len(t) == 2 + 2 * m or no("The number of pairs does not match m.")
rows = list(zip(t[2::2], t[3::2]))
all(1 <= a <= n and 1 <= b <= n and a != b for a, b in rows) or no("Each pair needs two different people from 1 to n.")
len({frozenset(r) for r in rows}) == m or no("Name each pair only once.")
''',
      ["What do you know about the people who are left out of a set in which nobody knows anybody?", "Does your argument work in both directions?",
       "How do you get from any sets to the largest and the smallest?", "What if nobody knows anybody?"],
      """
      Call a set *quiet* if no two of its members know each other, and *watching* if it contains at least one person of every pair who know each other.

      **S is quiet exactly when the others are watching.** The others fail to watch exactly when some pair has nobody among them, so when both persons of that pair are in S. That is exactly the case in which S is not quiet.

      **From any to best.** Taking the complement turns every quiet set of size k into a watching set of size n − k, and back. So if the largest quiet set has size q, there is a watching set of size n − q. A smaller watching set would have a quiet complement larger than q, which does not exist. So the smallest watching set has size n − q, and the two sizes add up to n.

      If nobody knows anybody, everyone together is quiet and the empty set is watching: n + 0 = n.

      The statement says nothing about how hard the sizes are to find. For general groups no fast method is known. If the people split into two sides that know each other only across, the smallest watching set is as large as the largest number of separate pairs, and a flow finds it.
      """,
      "It is easy to show that the complement of a quiet set is watching and to stop. That gives only one inequality. The other one needs the way back.")

claim("claim-split-opponents", "B12", True,
      "Go through the people in any order and put each into the team that has fewer of their opponents so far, left on a tie. In the end at least half of all pairs of opponents are in different teams.",
      "First line: n from 1 to 8 and the number of pairs m. Then m lines with two opponents each. The program goes through the people from 1 to n.",
      r'''
print("at least half")
''', r'''
n, m = map(int, input().split())
pairs = [tuple(map(int, input().split())) for _ in range(m)]
team = {}
for v in range(1, n + 1):
    against = [0, 0]
    for a, b in pairs:
        other = b if a == v else a if b == v else None
        if other in team:
            against[team[other]] += 1
    team[v] = 0 if against[0] <= against[1] else 1
split = sum(team[a] != team[b] for a, b in pairs)
print("at least half" if 2 * split >= m else f"only {split} of {m}")
''', r'''
len(t) >= 2 or no("The first line needs n and m.")
n, m = t[:2]
1 <= n <= 8 or no("n must be from 1 to 8.")
len(t) == 2 + 2 * m or no("The number of pairs does not match m.")
rows = list(zip(t[2::2], t[3::2]))
all(1 <= a <= n and 1 <= b <= n and a != b for a, b in rows) or no("Each pair needs two different people from 1 to n.")
len({frozenset(r) for r in rows}) == m or no("Name each pair only once.")
''',
      ["At which moment is the fate of a pair decided?", "Is every pair counted once and only once?", "Why may you add up the results of the single steps?",
       "What does a random choice of teams achieve on average?"],
      """
      Charge each pair of opponents to the person who is placed later. At that moment the other one already has a team, so it is decided now whether the pair is split, and this never changes. Every pair is charged exactly once.

      When person v is placed, let d be the number of pairs charged to v. The team v joins contains at most half of these d opponents, because it is the one with fewer. So at least d / 2 of the pairs are split.

      Add this up over all people. The numbers d add up to m, so at least m / 2 pairs are split.

      **Where the rule comes from.** Put everybody into a team by a coin toss. Each pair is split with chance 1 / 2, so on average m / 2 pairs are split. Some outcome must then be at least as good as the average. The rule above finds such an outcome without a coin: at each step it takes the choice that does not lower the average over the tosses still to come.
      """,
      "Saying that each person is split from at least half of their opponents is wrong, because later people may join. Counting only the opponents already placed repairs this and counts each pair once.")

claim("claim-less-and-less", "B12", False,
      "Choose from a list of objects, each at most once, the greatest value within a weight limit. Raising the limit by 1 never brings more than the raise by 1 before it brought.",
      "First how many objects, from 1 to 6, then a line `weight value` for each, both from 1 to 20.",
      r'''
print("yes")                   # each raise brings at most as much as the one before
''', r'''
n = int(input())
things = [tuple(map(int, input().split())) for _ in range(n)]
room = sum(w for w, v in things)
best = [0] * (room + 1)
for w, v in things:
    for r in range(room, w - 1, -1):
        best[r] = max(best[r], best[r - w] + v)
gains = [y - x for x, y in zip(best, best[1:])]
print("yes" if all(x >= y for x, y in zip(gains, gains[1:])) else "no")
''', r'''
t and 1 <= t[0] <= 6 or no("The first number says how many objects follow, from 1 to 6.")
len(t) == 1 + 2 * t[0] or no("Each object needs a weight and a value.")
all(1 <= x <= 20 for x in t[1:]) or no("Weights and values are from 1 to 20.")
''',
      ["What happens with a single object that weighs 2?", "Would the claim be true if objects could be cut into pieces?",
       "Which method relies on this property, and what does it return when the property is missing?"],
      """
      One object with weight 2 and value 1. The best values for the limits 0, 1 and 2 are 0, 0 and 1. The first raise brings nothing, the second brings 1.

      The feeling behind the claim is that the best things are taken first. That is right when objects can be cut: then you fill up by value per weight, and each further unit is worth at most as much as the one before. Whole objects make jumps.

      The property is called concave. It is what allows the trick of charging a fee for each unit instead of enforcing the limit: for each fee, one looks for the best value minus fees and adjusts the fee until the amount is right. If the gains do not fall steadily, no fee leads to some of the limits. For the object above, a fee above 1 / 2 per unit gives weight 0, a fee below gives weight 2, and no fee leads to the limit 1. So the property has to be proved for each problem, or at least checked against a slow solution on small cases.
      """,
      "Less and less gain is true for so many everyday things that it is not noticed as an assumption. A program built on it returns plausible numbers without any warning.",
      "1\n2 1\n")

claim("claim-pairs-of-wishes", "B12", False,
      "Every wish names two switch positions, such as switch 1 on or switch 2 off, and is met if at least one of them is right. If any two wishes can be met together, then all of them can be met together.",
      "First line: the number of switches v from 1 to 4 and of wishes c from 1 to 8. Then c lines with two numbers: 2 means switch 2 on, −2 means switch 2 off. Any two wishes must fit together.",
      r'''
print("possible")
''', r'''
from itertools import product
v, c = map(int, input().split())
wishes = [tuple(map(int, input().split())) for _ in range(c)]
ok = any(all(any(on[abs(x) - 1] == (x > 0) for x in w) for w in wishes)
         for on in product([False, True], repeat=v))
print("possible" if ok else "impossible")
''', r'''
from itertools import combinations_with_replacement, product
len(t) >= 2 and 1 <= t[0] <= 4 and 1 <= t[1] <= 8 or no("The first line needs v from 1 to 4 and c from 1 to 8.")
v, c = t[:2]
len(t) == 2 + 2 * c or no("Each wish needs two numbers.")
all(1 <= abs(x) <= v for x in t[2:]) or no("Name switches from 1 to v, with a minus sign for off.")
wishes = list(zip(t[2::2], t[3::2]))
met = lambda w, on: any(on[abs(x) - 1] == (x > 0) for x in w)
states = list(product([False, True], repeat=v))
for a, b in combinations_with_replacement(wishes, 2):
    any(met(a, s) and met(b, s) for s in states) or no(f"The wishes {a} and {b} already contradict each other.")
''',
      ["What does one wish force, if one of its two positions is wrong?", "Can you build a chain of such forced steps that contradicts its own beginning?",
       "Which exact condition decides whether all wishes can be met?"],
      """
      Three wishes: 1 on (named twice), 1 off or 2 on, 2 off (named twice). Any two can be met. All three cannot: the first forces switch 1 on, the second then forces switch 2 on, and the third forbids it.

      A wish *p or q* means two forced steps: if p is wrong, then q, and if q is wrong, then p. Such steps form chains, and a chain can be as long as you like. The contradiction then needs all of its wishes, and any two of them look harmless.

      The exact condition: draw an arrow for each forced step between the 2v positions. The wishes contradict each other exactly when, for some switch, a chain leads from on to off and another one leads from off back to on. In the words of graphs, both positions lie in the same strongly connected component. This can be checked in time proportional to the number of switches and wishes.
      """,
      "Checking pairs catches direct contradictions and gives a feeling of having checked everything. Consequences of consequences appear in no pair.",
      "2 3\n1 1\n-1 2\n-2 -2\n")

claim("claim-gcd-lcm-ends", "B12", True,
      "Take two numbers of a list of which neither divides the other, and replace them by their greatest common divisor and their least common multiple. Repeat as long as possible. This always ends, and the final numbers do not depend on your choices.",
      "First how many numbers, from 1 to 4, then that many whole numbers from 1 to 60.",
      r'''
from math import gcd, lcm
n = int(input())
a = list(map(int, input().split()))
for i in range(n):
    for j in range(i + 1, n):
        a[i], a[j] = gcd(a[i], a[j]), lcm(a[i], a[j])
print(*a)                      # one fixed order of choices
''', r'''
from math import gcd, lcm
n = int(input())
start = tuple(sorted(map(int, input().split())))
seen, todo, final = {start}, [start], set()
while todo:                    # follow every possible choice
    a = todo.pop()
    stuck = True
    for i in range(n):
        for j in range(i + 1, n):
            if a[j] % a[i]:    # sorted, so only the smaller one could divide the other
                stuck = False
                rest = a[:i] + a[i + 1:j] + a[j + 1:]
                b = tuple(sorted(rest + (gcd(a[i], a[j]), lcm(a[i], a[j]))))
                if b not in seen:
                    seen.add(b)
                    todo.append(b)
    if stuck:
        final.add(a)
print(" or ".join(" ".join(map(str, f)) for f in sorted(final)))
''', r'''
t and 1 <= t[0] <= 4 or no("The first number says how many follow, from 1 to 4.")
len(t) == t[0] + 1 or no("The count does not match the numbers that follow.")
all(1 <= x <= 60 for x in t[1:]) or no("Use numbers from 1 to 60.")
''',
      ["Which quantity grows with every step, and why can it not grow forever?", "What does a step do to the exponents of one prime?",
       "Why is the final list determined, and not only the moment when it ends?"],
      """
      **It ends.** Let g be the greatest common divisor of the two numbers and write them as g · u and g · v. Neither divides the other, so u and v are both larger than 1. They have no common factor, so the least common multiple is g · u · v. The sum changes from g(u + v) to g(1 + uv), which is larger by g(u − 1)(v − 1) > 0.

      The sum of the list is a whole number and grows with every step. It cannot grow forever: every number, now and later, divides the least common multiple L of the starting list, so with n numbers the sum is at most n · L.

      **The end is always the same.** Look at one prime p and write down its exponent in each number. A step replaces two exponents by the smaller and the larger of the two. So the collection of the n exponents of p never changes. They only move to other places.

      At the end, of every two numbers one divides the other. Sort the final list by size. Then each number divides the next one, so the exponents of every prime rise or stay equal along the list. The k-th number therefore has the k-th smallest exponent for each prime. These are determined by the starting list alone, and so is the number itself.

      The fixed double loop in the program reaches a list in which nothing is left to do, so it arrives at this same end.
      """,
      "Showing that the process ends is one claim, showing that all ways lead to the same end is another. The first needs something that grows, the second something that stays the same.")

"""Claims to prove or break, bands B01 to B04."""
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


claim("claim-halves", "B01", False,
      "For whole numbers a and b that are not negative, `(a + b) // 2` is the same as `a // 2 + b // 2`.",
      "Two whole numbers from 0 to 1,000 on one line, such as 4 6.",
      r'''
a, b = map(int, input().split())
print(a // 2 + b // 2)
''', r'''
a, b = map(int, input().split())
half = 0                       # count halves instead of dividing
while 2 * (half + 1) <= a + b:
    half += 1
print(half)
''', r'''
len(t) == 2 or no("Give exactly two numbers.")
all(0 <= x <= 1000 for x in t) or no("Both numbers must be from 0 to 1,000.")
''',
      ["Which pairs of odd and even have you tried?", "What is lost when an odd number is halved and rounded down?",
       "For which pairs does the rule hold after all?"],
      """
      Write a = 2p + r and b = 2q + s, where r and s are 0 or 1. Then a // 2 + b // 2 = p + q. The sum is a + b = 2(p + q) + r + s, so (a + b) // 2 = p + q + (r + s) // 2.

      The two sides differ exactly when r + s = 2, that is, when both numbers are odd. Each of them loses a half when it is rounded down, and two halves make a whole.

      What is true: the rule holds whenever at least one of the numbers is even. To repair it for all pairs, add `a % 2 * (b % 2)`, or `a & b & 1`.
      """,
      "Trying 4 and 6, then 3 and 8, looks convincing. The four cases even and even, even and odd, odd and even, odd and odd must all be checked. The last one is easy to forget.",
      "1 1\n")

claim("claim-round-up", "B01", True,
      "For a ≥ 0 and b ≥ 1, `(a + b - 1) // b` is the smallest number of boxes of size b that hold a things.",
      "Two whole numbers a and b on one line, a from 0 to 1,000 and b from 1 to 1,000.",
      r'''
a, b = map(int, input().split())
print((a + b - 1) // b)
''', r'''
a, b = map(int, input().split())
boxes = 0
while boxes * b < a:           # add boxes until everything fits
    boxes += 1
print(boxes)
''', r'''
len(t) == 2 or no("Give exactly two numbers.")
0 <= t[0] <= 1000 or no("a must be from 0 to 1,000.")
1 <= t[1] <= 1000 or no("b must be from 1 to 1,000.")
''',
      ["Does your argument cover a = 0?", "Does it cover the case in which a is a multiple of b?",
       "Did you show that the boxes are enough, and also that one box less is not?"],
      """
      Write a = qb + r with 0 ≤ r < b.

      **Case r = 0.** Then a + b − 1 = qb + (b − 1), and b − 1 is smaller than b, so the division gives q. With q boxes there is room for exactly a things. With q − 1 boxes there is room for a − b, which is less than a.

      **Case r ≥ 1.** Then a + b − 1 = (q + 1)b + (r − 1), and 0 ≤ r − 1 < b, so the division gives q + 1. With q boxes there is room for qb = a − r, which is less than a. With q + 1 boxes there is room for qb + b, more than a.

      In both cases the result is enough, and one box less is not. For a = 0 the first case applies with q = 0, and the answer is 0.
      """,
      "Many arguments show only that the boxes suffice. `a` boxes would suffice as well. The word smallest needs its own sentence.")

claim("claim-second-largest", "B01", False,
      "This finds the second largest of different numbers: walk through them, and whenever x beats the best so far, the old best becomes the second. All other numbers can be ignored.",
      "First how many numbers, from 2 to 8, then that many different whole numbers from −100 to 100.",
      r'''
n = int(input())
a = list(map(int, input().split()))
best, second = a[0], None
for x in a[1:]:
    if x > best:
        best, second = x, best
print(second)
''', r'''
n = int(input())
a = list(map(int, input().split()))
for x in a:
    if sum(y > x for y in a) == 1:     # exactly one number is larger
        print(x)
''', r'''
t and 2 <= t[0] <= 8 or no("The first number says how many follow, from 2 to 8.")
len(t) == t[0] + 1 or no("The count does not match the numbers that follow.")
len(set(t[1:])) == t[0] or no("The numbers must be different.")
all(-100 <= x <= 100 for x in t[1:]) or no("Use numbers from -100 to 100.")
''',
      ["What do best and second mean after the first k numbers, said in one sentence?", "What happens to that sentence when x is smaller than best?",
       "What if the largest number comes first?"],
      """
      The method keeps the promise that best is the largest so far. It does not keep the promise that second is the second largest so far. A number between the two is thrown away, although it should replace second. In 2 1 the largest comes first, nothing ever beats it, and second is never set.

      The repair adds one branch: if x is not larger than best but second is missing or x is larger than second, then second = x.

      With that, both promises hold after every step. If x beats best, the old best is the second largest. If x lies between them, x is. If x is below both, nothing changes. After the last number the promise says what we want.
      """,
      "A rising list such as 1 2 3 passes, and people test rising lists first. The method is right exactly when the second largest number stands somewhere before the largest.",
      "2\n2 1\n")

claim("claim-shared-minute", "B01", True,
      "Two bookings from s to e, where the end is not included, share a minute exactly when s1 < e2 and s2 < e1.",
      "Four whole numbers s1 e1 s2 e2 from 0 to 50 on one line, with s1 < e1 and s2 < e2.",
      r'''
s1, e1, s2, e2 = map(int, input().split())
print("yes" if s1 < e2 and s2 < e1 else "no")
''', r'''
s1, e1, s2, e2 = map(int, input().split())
shared = [m for m in range(51) if s1 <= m < e1 and s2 <= m < e2]
print("yes" if shared else "no")
''', r'''
len(t) == 4 or no("Give four numbers.")
all(0 <= x <= 50 for x in t) or no("Use numbers from 0 to 50.")
t[0] < t[1] and t[2] < t[3] or no("Each booking must end after it starts.")
''',
      ["Did you prove both directions of the word exactly?", "Which minute do they share, if they share one? Can you name it?",
       "Where did you use that each booking ends after it starts?", "What happens when one ends at the moment the other begins?"],
      """
      **If they share a minute m,** then s1 ≤ m < e2 and s2 ≤ m < e1. So s1 < e2 and s2 < e1.

      **If s1 < e2 and s2 < e1,** look at the later of the two starts, m = max(s1, s2). It is at least s1 and at least s2. It is smaller than e1, because s1 < e1 is given for every booking and s2 < e1 is assumed. In the same way it is smaller than e2. So m lies in both bookings.

      Bookings that touch, such as 1 to 3 and 3 to 5, fail the condition 3 < 3 and share nothing, as they should.
      """,
      "People list the pictures left, right, inside, and forget one. Naming the shared minute, the later start, covers all pictures at once.")

claim("claim-corners", "B02", True,
      "A board with r rows and c columns has lost its top left and its bottom right square. The rest can be covered with dominoes, two squares each, exactly when r + c is odd.",
      "Two whole numbers r and c on one line, with at least 2 and at most 20 squares in total, such as 2 3.",
      r'''
r, c = map(int, input().split())
print("yes" if (r + c) % 2 == 1 else "no")
''', r'''
r, c = map(int, input().split())
free = {(i, j) for i in range(r) for j in range(c)} - {(0, 0), (r - 1, c - 1)}


def cover(free):
    if not free:
        return True
    i, j = min(free)                       # the first open square needs a partner
    return any(p in free and cover(free - {(i, j), p}) for p in ((i, j + 1), (i + 1, j)))


print("yes" if cover(frozenset(free)) else "no")
''', r'''
len(t) == 2 or no("Give two numbers.")
min(t) >= 1 and 2 <= t[0] * t[1] <= 20 or no("The board needs 2 to 20 squares.")
''',
      ["What do you count to show that it is impossible?", "What if r and c are both odd, so that the number of squares is odd?",
       "For r + c odd, do you describe a covering for every size, or only for one example?", "Does your covering work for a single row?"],
      """
      Colour the square in row i and column j by the parity of i + j, starting with row 0 and column 0. Every domino covers one square of each colour.

      **r + c even.** The lost corners have the colours 0 and (r − 1) + (c − 1), which is even as well. If r and c are even, the full board has equally many squares of both colours, and now one colour has two fewer. No covering exists. If both are odd, the number of squares is odd · odd − 2, an odd number, and dominoes cover an even number.

      **r + c odd.** One of the numbers is even. Turn the board so that r is even and c is odd. The top row has lost its left square and keeps c − 1 squares, an even number, so it can be filled with lying dominoes. The bottom row has lost its right square and is filled the same way. Between them are r − 2 full rows, an even number. Pair them up and fill each pair with standing dominoes.

      With r = 2 there are no rows in between, and with c = 1 the two end rows are empty. Both are covered by the same description.
      """,
      "The colours only prove that something is impossible. That the other boards can be covered needs a construction, and it has to work for every size.")

claim("claim-biggest-joined", "B02", False,
      "To join positive numbers into the largest possible number, sort them as texts in falling alphabetical order and write them one after another.",
      "First how many numbers, from 1 to 6, then that many whole numbers from 1 to 999.",
      r'''
n = int(input())
a = input().split()
print("".join(sorted(a, reverse=True)))
''', r'''
from itertools import permutations
n = int(input())
a = input().split()
print(max(int("".join(p)) for p in permutations(a)))
''', r'''
t and 1 <= t[0] <= 6 or no("The first number says how many follow, from 1 to 6.")
len(t) == t[0] + 1 or no("The count does not match the numbers that follow.")
all(1 <= x <= 999 for x in t[1:]) or no("Use numbers from 1 to 999.")
''',
      ["What if one number is the beginning of another?", "How would you compare two numbers so that the better order for these two comes out?",
       "Is there a set of numbers for which the simple rule is right?"],
      """
      In alphabetical order 10 comes after 1, so falling order puts 10 first and gives 101. The other order gives 110. The alphabet treats a text that is the beginning of another as smaller, whatever would follow it in the joined number.

      A rule that works compares the two joined results: x goes before y if x + y, joined as texts, is larger than y + x. For a number x with k digits, this is the same as comparing the single value x / (10ᵏ − 1), so the rule never contradicts itself. If an arrangement breaks the rule, two neighbours in it break the rule, and swapping these two makes the whole number larger, because the digits before and after them do not move.

      The simple rule is right when all numbers have the same number of digits. Then the alphabet and the numerical order agree, and no text is the beginning of another.
      """,
      "The rule looks right with 9, 34 and 5. Trouble needs two numbers of different length that begin alike. A test set in which all numbers have the same length cannot show it.",
      "2\n1 10\n")

claim("claim-clamp-at-end", "B02", False,
      "A robot walks in a corridor with places 0 to n − 1 and ignores a step into a wall. Its final place is start + (number of R) − (number of L), moved into the range 0 to n − 1 if it lies outside.",
      "First line: n and the start, n from 1 to 10. Second line: up to 12 letters L and R.",
      r'''
n, at = map(int, input().split())
moves = input().strip()
end = at + moves.count("R") - moves.count("L")
print(max(0, min(n - 1, end)))
''', r'''
n, at = map(int, input().split())
for m in input().strip():
    step = 1 if m == "R" else -1
    if 0 <= at + step < n:
        at += step
print(at)
''', r'''
import sys
lines = sys.stdin.read().split("\n")
try:
    n, at = map(int, lines[0].split())
except ValueError:
    sys.exit("The first line needs two whole numbers.")
moves = lines[1].strip() if len(lines) > 1 else ""
if not 1 <= n <= 10 or not 0 <= at < n:
    sys.exit("n must be from 1 to 10 and the start from 0 to n - 1.")
if not 1 <= len(moves) <= 12 or set(moves) - {"L", "R"}:
    sys.exit("The second line needs 1 to 12 letters, only L and R.")
''',
      ["Does the order of the moves matter?", "What does an ignored step do to all later places?", "When is the formula right?"],
      """
      In a corridor with two places, start at 0 and walk LR. The L is ignored, the R leads to 1. The formula sees one L and one R, lets them cancel, and answers 0.

      An ignored step is lost. It does not wait to be cancelled later. So the result depends on where the robot was at each moment, and not only on the counts.

      The formula is right if the robot never bumps into a wall. For the general case follow the walk step by step. That costs one step for each letter, which is hardly more than counting the letters.
      """,
      "The formula holds for all walks that bump only at the very end, such as RRRR. Those are the ones people try, because they think of the wall as the end of the story.",
      "2 0\nLR\n", numbers=False)

claim("claim-every-third-free", "B03", True,
      "In a shop you put your items into groups of three, and the cheapest of each group is free. Sorting by falling price and taking three neighbours at a time gives the lowest total. Items left over are paid in full.",
      "First how many items, from 1 to 7, then that many prices from 1 to 20.",
      r'''
n = int(input())
p = sorted(map(int, input().split()), reverse=True)
print(sum(p) - sum(p[2::3]))
''', r'''
from itertools import combinations
n = int(input())
p = list(map(int, input().split()))


def most_free(left):                        # try every way of forming groups
    best = 0
    for g in combinations(left, 3):
        rest = list(left)
        for i in g:
            rest.remove(i)
        best = max(best, min(p[i] for i in g) + most_free(rest))
    return best


print(sum(p) - most_free(list(range(n))))
''', r'''
t and 1 <= t[0] <= 7 or no("The first number says how many follow, from 1 to 7.")
len(t) == t[0] + 1 or no("The count does not match the prices that follow.")
all(1 <= x <= 20 for x in t[1:]) or no("Prices are from 1 to 20.")
''',
      ["How large can the first free item be, in any grouping? And the second?", "Do you compare with every grouping, or only with one you thought of?",
       "What about equal prices and items left over?"],
      """
      Let p₁ ≥ p₂ ≥ p₃ ≥ … be the sorted prices. The method makes p₃, p₆, p₉, … free.

      Take any grouping and list its free items by falling price: f₁ ≥ f₂ ≥ … . Look at the k-th of them. The groups that belong to f₁ to f_k contain 3k items, and each of these items costs at least f_k, because no item is cheaper than the free one of its own group. So at least 3k items cost f_k or more, and that means p at position 3k is at least f_k.

      This holds for each k. A grouping has at most n // 3 groups, and the method forms that many. So the free items of the method are worth at least as much, one by one, as those of any other grouping. The total of all prices is fixed, so the amount paid is the lowest.

      Equal prices need no special treatment, because the argument only uses at least.
      """,
      "Exchanging two items in a picture shows that one particular change does not help. The claim is about all groupings, so the bound for the k-th free item has to hold for each of them.")

claim("claim-three-number-product", "B03", False,
      "For two numbers, gcd(a, b) · lcm(a, b) = a · b. In the same way gcd(a, b, c) · lcm(a, b, c) = a · b · c.",
      "Three whole numbers from 1 to 100 on one line.",
      r'''
a, b, c = map(int, input().split())
print(a * b * c)
''', r'''
a, b, c = map(int, input().split())
g = max(d for d in range(1, a + 1) if a % d == b % d == c % d == 0)
m = max(a, b, c)
while m % a or m % b or m % c:
    m += 1
print(g * m)
''', r'''
len(t) == 3 or no("Give three numbers.")
all(1 <= x <= 100 for x in t) or no("Use numbers from 1 to 100.")
''',
      ["Why is the rule for two numbers true? Look at one prime at a time.", "How many exponents does the sum need, and how many do smallest and largest give you?",
       "Is there an example in which only one prime occurs?"],
      """
      With 1, 2 and 2 the greatest common divisor is 1 and the least common multiple is 2, so the left side is 2. The product is 4.

      Look at one prime p and its exponents x, y, z in the three numbers. The gcd takes the smallest exponent, the lcm the largest. For two numbers, smallest + largest = x + y, because there are only two. For three numbers the exponent in the middle is missing.

      So the claim holds exactly when for each prime the middle exponent is 0, that is, when each prime divides at most one of the three numbers. In other words, when every two of them share no factor.
      """,
      "The step from two to three says in the same way without looking at why the rule for two is true. Its reason uses that two values are always one smallest and one largest.",
      "1 2 2\n")

claim("claim-bracket-height", "B03", True,
      "A text of `(` and `)` can be read as properly nested brackets exactly when it has as many `(` as `)` and no beginning of it has more `)` than `(`.",
      "One line with 1 to 16 characters, only ( and ).",
      r'''
s = input().strip()
height, low = 0, 0
for c in s:
    height += 1 if c == "(" else -1
    low = min(low, height)
print("yes" if height == 0 and low == 0 else "no")
''', r'''
s = input().strip()
while "()" in s:                # remove closed pairs until none is left
    s = s.replace("()", "")
print("yes" if s == "" else "no")
''', r'''
import sys
s = sys.stdin.read().strip()
if not 1 <= len(s) <= 16 or set(s) - {"(", ")"}:
    sys.exit("Use 1 to 16 brackets, only ( and ).")
''',
      ["What does properly nested mean, precisely enough to use it in a proof?", "Did you show that nested texts fulfil both conditions?",
       "Did you show that both conditions are enough?", "On what does your induction run, and what is its smallest case?"],
      """
      **Definition.** The empty text is nested. If A and B are nested, so are (A) and AB. Nothing else is. The height after a beginning is its number of `(` minus its number of `)`.

      **Nested texts fulfil the conditions.** The empty text does. In (A) the heights of A are raised by 1, and the last bracket brings 1 back to 0. In AB the heights of A come first and end at 0, then those of B follow. So the height is never negative and ends at 0.

      **The conditions are enough.** Use induction on the length. The empty text is nested. Otherwise the first character is `(`, because `)` would make the height negative. Let k be the first place after the start where the height returns to 0. It exists, because the height ends at 0. Character k is a `)`. Between the first bracket and character k the height is at least 1, so the inner part A, measured on its own, never goes below 0 and ends at 0. The part B after k starts at height 0 and also fulfils both conditions. A and B are shorter, so they are nested, and the text (A)B is nested as well.

      The reference removes `()` until nothing more can be removed. That is another way to describe the same texts.
      """,
      "Many arguments split the text at the first `)`. For `(()())` that does not give two smaller valid texts. The right place is the first return to height 0.",
      numbers=False)

claim("claim-two-bracket-kinds", "B03", False,
      "A text with round and square brackets is properly nested exactly when it is properly nested for the round ones alone and for the square ones alone.",
      "One line with 1 to 12 characters from ( ) [ ].",
      r'''
s = input().strip()


def nested(opening, closing):
    height = 0
    for c in s:
        height += (c == opening) - (c == closing)
        if height < 0:
            return False
    return height == 0


print("yes" if nested("(", ")") and nested("[", "]") else "no")
''', r'''
s = input().strip()
old = None
while s != old:                 # remove closed pairs until nothing changes
    old = s
    s = s.replace("()", "").replace("[]", "")
print("yes" if s == "" else "no")
''', r'''
import sys
s = sys.stdin.read().strip()
if not 1 <= len(s) <= 12 or set(s) - set("()[]"):
    sys.exit("Use 1 to 12 characters from ( ) [ ].")
''',
      ["What do two counters forget that one stack remembers?", "Is one direction of the claim true?",
       "Can a shorter text than yours break it?"],
      """
      In `([)]` the round brackets form a pair, and so do the square ones. Yet the round pair closes while the square one inside it is still open.

      Two counters know how many brackets of each kind are open. They do not know which was opened last. A stack keeps exactly this order: a closing bracket must match the one on top.

      One direction is true. If a text is properly nested, removing all square brackets leaves properly nested round ones, and the other way round. The claim fails in the direction from the two parts back to the whole, because the parts say nothing about how they are woven together.
      """,
      "The word exactly hides two statements. The true one is easy to see and is easily taken as evidence for the other.",
      "([)]\n", numbers=False)

claim("claim-swaps-by-misplaced", "B04", False,
      "To sort a permutation by swapping any two positions, you need m / 2 swaps, rounded up, where m is the number of elements that are not in their place.",
      "First n from 1 to 6, then the numbers 1 to n in some order.",
      r'''
n = int(input())
p = list(map(int, input().split()))
m = sum(x != i for i, x in enumerate(p, start=1))
print((m + 1) // 2)
''', r'''
from collections import deque
n = int(input())
start = tuple(map(int, input().split()))
goal = tuple(range(1, n + 1))
steps, queue = {start: 0}, deque([start])
while goal not in steps:                    # search all orders, ring by ring
    p = queue.popleft()
    for i in range(n):
        for j in range(i):
            q = list(p)
            q[i], q[j] = q[j], q[i]
            q = tuple(q)
            if q not in steps:
                steps[q] = steps[p] + 1
                queue.append(q)
print(steps[goal])
''', r'''
t and 1 <= t[0] <= 6 or no("The first number is n, from 1 to 6.")
sorted(t[1:]) == list(range(1, t[0] + 1)) or no("Give the numbers 1 to n, each exactly once.")
''',
      ["How many elements can one swap bring home at most, and when does it bring home two?", "What does a swap do to the cycles of the permutation?",
       "For which permutations is the claim right?"],
      """
      One swap brings home at most two elements, so at least m / 2 swaps are needed. The claim treats this lower bound as if it could always be reached. Two elements come home at once only if each stands in the place of the other.

      In 2 3 4 1 no two elements have exchanged places. The first swap can bring home only one of them. Three swaps are needed, not two.

      The right number is n minus the number of cycles, where an element at home is a cycle of its own. A swap either splits one cycle into two or joins two into one, so the number of cycles rises by at most 1. It has to reach n. And splitting is always possible: put any misplaced element into its place, and it becomes a cycle of its own.

      The claim is right when all cycles have length 1 or 2, apart from at most one of length 3, and in no other case.
      """,
      "Showing that fewer swaps are impossible is half of the work. That the number is enough has to be shown by a method that reaches it.",
      "4\n2 3 4 1\n")

claim("claim-step-one-zero", "B04", True,
      "In a list of whole numbers whose neighbours differ by at most 1, the first is at most 0 and the last at least 0. Then halving finds a 0, although the list is not sorted.",
      "First how many numbers, from 1 to 12, then the numbers. Neighbours may differ by at most 1, the first must be at most 0 and the last at least 0.",
      r'''
n = int(input())
a = list(map(int, input().split()))
lo, hi = 0, n - 1
while hi - lo > 1:
    mid = (lo + hi) // 2
    if a[mid] <= 0:
        lo = mid
    else:
        hi = mid
print("found" if 0 in (a[lo], a[hi]) else "missed")
''', r'''
n = int(input())
a = list(map(int, input().split()))
print("found" if any(x == 0 for x in a) else "missed")
''', r'''
t and 1 <= t[0] <= 12 or no("The first number says how many follow, from 1 to 12.")
a = t[1:]
len(a) == t[0] or no("The count does not match the numbers that follow.")
all(abs(x - y) <= 1 for x, y in zip(a, a[1:])) or no("Neighbours may differ by at most 1.")
a[0] <= 0 <= a[-1] or no("The first must be at most 0 and the last at least 0.")
''',
      ["Which statement about a[lo] and a[hi] stays true during the search?", "Why does the search end?",
       "Where exactly do you use that neighbours differ by at most 1?", "What about a list with one element?"],
      """
      **Invariant:** a[lo] ≤ 0 ≤ a[hi]. It holds at the start by assumption. If a[mid] ≤ 0, moving lo to mid keeps it. Otherwise a[mid] > 0, and moving hi to mid keeps it.

      **End:** while hi − lo > 1, the middle lies strictly between them, so the distance shrinks with each turn. The loop ends with hi − lo ≤ 1.

      **Result:** if lo = hi, then a[lo] is at most 0 and at least 0, so it is 0. If hi = lo + 1, the two values are neighbours with a[lo] ≤ 0 ≤ a[hi] and a difference of at most 1. Two whole numbers with a negative one below and a positive one above 0 would differ by at least 2. So one of the two is 0, and the program looks at both.

      The list need not be sorted. The search does not claim that a zero is on one side only. It keeps a side on which there certainly is one.
      """,
      "It is tempting to say that binary search needs a sorted list and to stop there. It needs a reason why the kept half still contains an answer. Being sorted is one such reason, not the only one.")

claim("claim-rooms-by-overlap", "B04", False,
      "Bookings run from s to e, the end not included. If some booking overlaps k others and none overlaps more, then k + 1 rooms are needed.",
      "First how many bookings, from 1 to 6, then a line `s e` for each, with 0 ≤ s < e ≤ 12.",
      r'''
n = int(input())
b = [tuple(map(int, input().split())) for _ in range(n)]
most = max(sum(s < f and u < e for u, f in b) for s, e in b)   # counts itself as well
print(most)
''', r'''
from itertools import product
n = int(input())
b = [tuple(map(int, input().split())) for _ in range(n)]


def fits(plan):
    return all(plan[i] != plan[j] or b[i][1] <= b[j][0] or b[j][1] <= b[i][0]
               for i in range(n) for j in range(i))


rooms = 1                                   # try every plan with 1 room, then 2, ...
while not any(fits(p) for p in product(range(rooms), repeat=n)):
    rooms += 1
print(rooms)
''', r'''
t and 1 <= t[0] <= 6 or no("The first number says how many bookings follow, from 1 to 6.")
len(t) == 1 + 2 * t[0] or no("Each booking needs a start and an end.")
all(0 <= s < e <= 12 for s, e in zip(t[1::2], t[2::2])) or no("Each booking needs 0 <= s < e <= 12.")
''',
      ["Do the k others also overlap each other?", "Which moment of the day decides how many rooms are needed?",
       "Is k + 1 at least always enough?"],
      """
      A long booking from 0 to 2 overlaps one from 0 to 1 and one from 1 to 2. So k = 2, and the claim asks for 3 rooms. But the two short ones follow each other and can share a room. Two rooms are enough.

      Overlapping the same booking does not mean overlapping each other. What forces rooms apart is a single moment at which several bookings run at once.

      The true number is the largest number of bookings that run at the same moment. Fewer rooms are impossible at that moment. And they are enough: go through the bookings by start and give each a free room. When a booking starts, every occupied room holds a booking that runs at this very moment, so one room of the largest number is still free.

      k + 1 is always enough, but it can be far too many.
      """,
      "The picture people draw has all bookings on top of one another. There the two numbers agree. Draw one long booking with several short ones below it.",
      "3\n0 2\n0 1\n1 2\n")

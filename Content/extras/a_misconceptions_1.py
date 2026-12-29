"""Common wrong beliefs, bands B00 to B04. Each program settles the matter without input."""
misconceptions = []


def wrong(id, skill, claim, code, shows, truth):
    misconceptions.append(dict(id=id, skill=skill, claim=claim, truth=truth, code=code, shows=shows))


wrong("mc-names-stay-linked", "assign-swap",
      "After `copy = price`, the two names stay linked, so changing `price` changes `copy` too.",
      """
      price = 5
      copy = price
      price = 9
      print(copy, price)
      """, "5 9",
      "`copy = price` looks up the value once and puts a second label on it. The next line moves the label `price` to 9 and leaves `copy` alone. "
      "In maths = states a fact that stays true. In Python it is an action that happens once, at that line.")

wrong("mc-input-is-number", "read-convert",
      "If I type 7, `input()` hands my program the number 7.",
      """
      import io, sys
      sys.stdin = io.StringIO("7\\n")   # pretend somebody typed 7 and pressed Return

      typed = input()
      print(typed * 3)
      print(int(typed) * 3)
      """, "777\n21",
      "`input()` always returns text, whatever was typed. Repeating the text \"7\" three times gives 777. Convert once, right where you read: "
      "`n = int(input())`. The mistake often stays hidden, because `print` shows the text 7 and the number 7 the same way.")

wrong("mc-range-includes-end", "loop-countdown",
      "`range(1, 5)` runs through 1, 2, 3, 4 and 5.",
      """
      turns = list(range(1, 5))
      print(turns)
      print(len(turns), 5 - 1)
      """, "[1, 2, 3, 4]\n4 4",
      "The second number is where counting stops, and it is not used itself. That looks odd until you count the turns: there are exactly end − start of them. "
      "To include 5, write `range(1, 6)`. For an unknown last value `n`, write `range(1, n + 1)`.")

wrong("mc-print-gives-back", "return-vs-print",
      "A function that prints its result has given me the result.",
      """
      def double(x):
          print(2 * x)

      answer = double(4)
      print(answer)
      """, "8\nNone",
      "`print` shows something to a person. `return` hands a value to the line that made the call. This function shows 8, returns nothing, and so `answer` is `None`. "
      "Use `return 2 * x` and let the caller decide whether to print.")

wrong("mc-floor-drops-decimals", "integer-division",
      "`-7 // 2` is -3, because whole-number division just drops the decimals.",
      """
      print(-7 // 2, -7 % 2)
      print(int(-7 / 2))
      """, "-4 1\n-3",
      "Python rounds down, towards the smaller number, so −3.5 becomes −4. The remainder is then never negative when you divide by a positive number. "
      "C++ and Rust do drop the decimals: there −7 / 2 is −3 and −7 % 2 is −1. The same formula can give different answers in two languages as soon as a value is negative.")

wrong("mc-or-shares-comparison", "boolean-logic",
      '`letter == "a" or "e"` checks whether the letter is a or e.',
      """
      letter = "x"
      print(bool(letter == "a" or "e"))
      print(letter == "a" or letter == "e")
      print(letter in "ae")
      """, "True\nFalse\nFalse",
      'Python reads it as `(letter == "a") or ("e")`. A text that is not empty counts as true, so the whole condition is true for every letter. '
      'Repeat the comparison on both sides of `or`, or ask `letter in ("a", "e")`.')

wrong("mc-length-is-what-i-see", "string-walk",
      "`len(word)` tells me how many letters I see on the screen.",
      """
      one = "\\u00e9"          # é as a single character
      two = "e\\u0301"         # e followed by a separate accent
      print(len(one), len(two), one == two)
      print(len(one.encode("utf-8")), len(two.encode("utf-8")))
      """, "1 2 False\n2 3",
      "`len` counts code points. One visible letter can be built from several, and two texts that look the same can be different. "
      "Bytes are a third count: C++ `size()` and Rust `len()` report those. If you compare text that people typed, normalise both sides first with `unicodedata.normalize(\"NFC\", s)`.")

wrong("mc-max-starts-at-zero", "running-extreme",
      "Starting the largest value at 0 is safe.",
      """
      night = [-8, -3, -11]
      best = 0
      for t in night:
          if t > best:
              best = t
      print(best, max(night))
      """, "0 -3",
      "The program reports 0, a temperature nobody measured. Zero wins against every negative value. Start with a value that is really in the list, "
      "`best = night[0]`, and decide separately what an empty list should mean.")

wrong("mc-tests-pass-so-right", "test-design",
      "My function gives the right answer for four different years, so the leap year rule is right.",
      """
      import calendar

      def leap(y):
          return y % 4 == 0

      for y in (2023, 2024, 2000, 1996):
          assert leap(y) == calendar.isleap(y)
      print("four tests passed")
      print([y for y in range(1896, 2001) if leap(y) != calendar.isleap(y)])
      """, "four tests passed\n[1900]",
      "All four tests are cases where the missing part of the rule makes no difference. A passing test only speaks for the inputs that behave like it. "
      "Choose inputs from every part of the rule: divisible by 4, by 100, by 400, and by none of them.")

wrong("mc-remove-while-looping", "simulation",
      "I can remove items from a list while a `for` loop walks over it.",
      """
      queue = [4, 6, 7, 8]
      for x in queue:
          if x % 2 == 0:
              queue.remove(x)
      print(queue)
      print([x for x in [4, 6, 7, 8] if x % 2 != 0])
      """, "[6, 7]\n[7]",
      "The loop remembers a position, not an item. Removing 4 slides 6 into position 0 while the loop moves on to position 1, so 6 is never looked at. "
      "Build a new list of what you want to keep. In C++, erasing inside a loop is worse: it can leave you with an invalid iterator.")

wrong("mc-sort-returns-list", "sort-keys",
      "`times = times.sort()` stores the sorted list.",
      """
      times = [31, 12, 25]
      result = times.sort()
      print(result)
      print(times)
      print(sorted([31, 12, 25]))
      """, "None\n[12, 25, 31]\n[12, 25, 31]",
      "`list.sort()` rearranges the list itself and returns `None`. Assigning the result throws the list away. "
      "Use `times.sort()` on its own line, or `sorted(times)` when you need a new list and want to keep the old order.")

wrong("mc-star-copies-rows", "counting",
      "`[[0] * 3] * 2` makes a table with two separate rows.",
      """
      shared = [[0] * 3] * 2
      shared[0][1] = 7
      print(shared)

      separate = [[0] * 3 for _ in range(2)]
      separate[0][1] = 7
      print(separate)
      """, "[[0, 7, 0], [0, 7, 0]]\n[[0, 7, 0], [0, 0, 0]]",
      "The star repeats a reference to one and the same row, so a change shows up in every row. The inner `[0] * 3` is harmless, because the numbers inside it cannot be changed in place. "
      "Build rows in a comprehension, which makes a new list on each turn.")

wrong("mc-decimals-are-exact", "integer-width",
      "`0.1 + 0.2 == 0.3` is true.",
      """
      print(0.1 + 0.2 == 0.3)
      print(0.1 + 0.2)
      print(10 + 20 == 30)
      """, "False\n0.30000000000000004\nTrue",
      "A `float` stores binary fractions, and 0.1 has no exact binary form, just as 1/3 has no exact decimal form. Count in the smallest unit instead, such as cents or tenths, "
      "and use whole numbers. If you must compare measured values, ask whether they are close: `abs(a - b) < 1e-9`, with a tolerance that fits their size.")

wrong("mc-average-cannot-overflow", "integer-width",
      "In C++ the average of two `int` values cannot overflow, because the average always fits in an `int`.",
      """
      def as_int32(x):                       # what 32 bits would keep
          return (x + 2**31) % 2**32 - 2**31

      a, b = 2_000_000_000, 1_000_000_000
      print(as_int32(a + b))
      print(a + (b - a) // 2)
      """, "-1294967296\n1500000000",
      "The result fits, but the sum on the way there does not. The limit applies to every step, not only to the final value. In C++ signed overflow is undefined, so not even this wrong number is promised. "
      "Widen before adding, or use `a + (b - a) / 2` when both have the same sign. C++20 also has `std::midpoint`.")

wrong("mc-parity-is-enough", "parity",
      "The total of 1, 2 and 5 is 8, an even number, so plus and minus signs can produce every even total from -8 to 8.",
      """
      from itertools import product
      totals = {a * 1 + b * 2 + c * 5 for a, b, c in product((1, -1), repeat=3)}
      print(sorted(totals))
      print(0 in totals)
      """, "[-8, -6, -4, -2, 2, 4, 6, 8]\nFalse",
      "Parity proves that an odd total is impossible. It never proves that an even one is possible. Here 0 has the right parity and still cannot be reached, because 1 + 2 is smaller than 5. "
      "A rule that excludes answers and a method that builds one are two separate pieces of work.")

wrong("mc-reading-adds-nothing", "frequency-map",
      "Looking up a missing key in a `defaultdict` only reads it.",
      """
      from collections import Counter, defaultdict
      boxes = defaultdict(int, {"red": 2})
      boxes["blue"]
      print(len(boxes), dict(boxes))

      tally = Counter({"red": 2})
      tally["blue"]
      print(len(tally))
      """, "2 {'red': 2, 'blue': 0}\n1",
      "Square brackets on a `defaultdict` create the missing entry and store it. If you count keys afterwards, you count your own questions too. "
      "Ask with `\"blue\" in boxes` or `boxes.get(\"blue\", 0)`. A `Counter` answers 0 without storing anything.")

wrong("mc-in-costs-one-step", "set-membership",
      "`x in seen` costs the same whether `seen` is a list or a set.",
      """
      class Number:
          asked = 0
          def __init__(self, v): self.v = v
          def __hash__(self): return hash(self.v)
          def __eq__(self, other):
              Number.asked += 1
              return self.v == other.v

      items = [Number(i) for i in range(1000)]
      Number(999) in items
      print("list:", Number.asked)

      as_set = set(items)
      Number.asked = 0
      Number(999) in as_set
      print("set:", Number.asked)
      """, "list: 1000\nset: 1",
      "A list has to compare one element after another. A set uses the hash to go to the right place, and on average makes a small constant number of comparisons. "
      "For one question about ten items it does not matter. Inside a loop over 100,000 items it decides whether the program finishes.")

wrong("mc-nearest-first-is-shortest", "greedy-choice",
      "To visit all stops with the least walking, always go to the nearest stop that is left.",
      """
      from itertools import permutations
      stops = [2, 4, -3]                     # places on one street, you start at 0

      def walk(order):
          at, total = 0, 0
          for s in order:
              total, at = total + abs(s - at), s
          return total

      left, at, order = stops[:], 0, []
      while left:
          at = min(left, key=lambda s: abs(s - at))
          left.remove(at)
          order.append(at)
      print(order, walk(order))
      best = min(permutations(stops), key=walk)
      print(list(best), walk(best))
      """, "[2, 4, -3] 11\n[-3, 2, 4] 10",
      "The nearest stop is 2, and from there 4 looks close as well. Only then do you pay for the long way back to −3. A choice that is best right now can make every later choice worse. "
      "A greedy rule needs a reason why it never blocks a better plan. Without one, compare it with all orders on small cases.")

wrong("mc-range-sum-off-by-one", "prefix-sums",
      "With running totals `p`, the sum of positions l to r is `p[r] - p[l]`.",
      """
      a = [5, 1, 4, 2]
      p = [0]
      for x in a:
          p.append(p[-1] + x)
      l, r = 1, 2
      print(p)
      print(p[r] - p[l], p[r + 1] - p[l], sum(a[l:r + 1]))
      """, "[0, 5, 6, 10, 12]\n1 5 5",
      "`p[i]` is the sum of the first i elements, so it does not contain `a[i]`. Subtracting `p[r]` leaves out the last element of the range. Use `p[r + 1] - p[l]`, "
      "or describe ranges with an end that is not included and write `p[end] - p[start]`. Say in words what `p[i]` means before you subtract.")

wrong("mc-partner-may-be-myself", "pair-lookup",
      "There is a pair with sum 10 exactly when some x in the list has 10 - x in the list.",
      """
      from itertools import combinations
      a = [5, 3, 8]
      print(any(10 - x in a for x in a))
      print(any(x + y == 10 for x, y in combinations(a, 2)))
      """, "True\nFalse",
      "The 5 finds itself. One ticket cannot be used twice. Walk through the list once and look for the partner only among the elements you have already passed, then add the current one. "
      "With `[5, 5]` that rule correctly finds a pair, because the second 5 meets the first.")

wrong("mc-shorter-window-smaller-sum", "variable-window",
      "When a window's sum is too large, dropping its left element makes the sum smaller.",
      """
      a = [-4, 3, 6]
      left = 0
      total = sum(a)
      while total > 4 and left < len(a):
          print(a[left:], total)
          total -= a[left]
          left += 1
      print(sum(a[0:2]), sum(a[1:2]))
      """, "[-4, 3, 6] 5\n[3, 6] 9\n[6] 6\n-1 3",
      "Dropping a negative number makes the sum larger. The shrinking window relies on every element being at least 0. With mixed signs it walks past good windows. "
      "For exact sums with signed values, use prefix sums and remember how often each prefix has occurred.")

wrong("mc-halving-always-ends", "binary-search",
      "Every binary search ends, because the range is cut in half on each turn.",
      """
      lo, hi = 3, 4                          # the answer is 4: too_small(3) is True
      for turn in range(4):
          mid = (lo + hi) // 2
          print(lo, hi, "mid", mid)
          if mid < 4:
              lo = mid                       # should be mid + 1
          else:
              hi = mid
      """, "3 4 mid 3\n3 4 mid 3\n3 4 mid 3\n3 4 mid 3",
      "With two candidates left, `(lo + hi) // 2` is `lo`. Setting `lo = mid` then changes nothing, and the loop repeats forever. "
      "If mid has been ruled out, say so with `lo = mid + 1`. If your version needs `lo = mid`, round the middle up. Always try the two-element case by hand.")

wrong("mc-compare-with-previous-booking", "intervals",
      "After sorting by start, a booking overlaps an earlier one only if it starts before the booking just before it ends.",
      """
      bookings = [(1, 10), (2, 3), (5, 6)]
      previous_end, furthest_end = None, 0
      for start, end in bookings:
          if previous_end is not None:
              print(start, "previous:", start < previous_end, "furthest:", start < furthest_end)
          previous_end = end
          furthest_end = max(furthest_end, end)
      """, "2 previous: True furthest: True\n5 previous: False furthest: True",
      "The booking from 1 to 10 is still running at 5. The one just before, from 2 to 3, ended long ago and hides it. Keep the furthest end seen so far, not the last one. "
      "A short interval inside a long one is the test case that shows the difference.")

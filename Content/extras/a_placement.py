"""Sixteen questions, two for each band from B00 to B07. They find a place to start and judge nobody."""
placement = []


def ask(id, band, kind, q, options, answer, why, code=""):
    placement.append(dict(id=id, kind=kind, band=band, q=q, code=code, options=options, answer=answer, why=why))


ask("place-01", "B00", "read", "What does this program show?",
    ["20", "22", "16", "7"], 2,
    "Only numbers larger than 4 are added: 9 and 7. The 4 itself is not larger than 4. If 20 looked right, look at the boundary lesson. If 7 did, look at the lesson on adding up in a loop.",
    """
    total = 0
    for n in [4, 9, 2, 7]:
        if n > 4:
            total = total + n
    print(total)
    """)

ask("place-02", "B00", "debug", "The program should show 3, 2, 1 and then go. It shows 3, 2 and then go. Which change repairs it?",
    ["Line 1: `n = 4`", "Line 2: `while n >= 1:`", "Line 3: `print(n + 1)`", "Line 4: `n = n - 2`"], 1,
    "At n = 1 the condition `n > 1` is already false, so 1 is never shown. Starting at 4 adds a wrong line at the top and still leaves out the 1.",
    """
    n = 3
    while n > 1:
        print(n)
        n = n - 1
    print("go")
    """)

ask("place-03", "B01", "write", "Eggs are packed six to a carton, and every egg needs a place. There are `n` eggs, and n may be 0. Which line gives the number of cartons for every n?",
    ["`print(n // 6)`", "`print(n // 6 + 1)`", "`print(round(n / 6))`", "`print((n + 5) // 6)`"], 3,
    "Try 0, 6 and 7. The answers must be 0, 1 and 2. Adding 5 before the division pushes every started carton over the next multiple of six and leaves full cartons alone.")

ask("place-04", "B01", "read", "What does this program show?",
    ["eca", "ec", "ace", "edcba"], 0,
    "The positions are 4, 2 and 0, counted backwards in steps of two. The stop value −1 is not used itself, so position 0 still belongs to the walk.",
    """
    word = "abcde"
    out = ""
    for i in range(len(word) - 1, -1, -2):
        out = out + word[i]
    print(out)
    """)

ask("place-05", "B02", "reason", "A program compares every item with every other item. With 2,000 items it needs about one second. Roughly how long will it need for 20,000 items?",
    ["10 seconds", "20 seconds", "100 seconds", "1,000 seconds"], 2,
    "Ten times as many items give about a hundred times as many pairs. Estimating like this before writing code is what the band around counting and sorting practises.")

ask("place-06", "B02", "debug", "Players should be listed with the most points first, and players with equal points by name from A to Z. The program shows Cy, Bo, Ana. Which change makes it right for every list?",
    ["`key=lambda r: (r[1], r[0])` without `reverse`", "`key=lambda r: r[1], reverse=True`",
     "`for name, points in reversed(rows):`", "`key=lambda r: (-r[1], r[0])` without `reverse`"], 3,
    "`reverse=True` turns both rules around, the points and the names. The minus sign turns only the points. Sorting by points alone keeps the order in which equal players were entered, and that is not the alphabet.",
    """
    rows = [("Bo", 7), ("Ana", 7), ("Cy", 9)]
    rows.sort(key=lambda r: (r[1], r[0]), reverse=True)
    for name, points in rows:
        print(name, points)
    """)

ask("place-07", "B03", "write", "A list `a` holds up to 200,000 whole numbers in any order. Values may repeat and may be negative. Which function tells you in about a second whether two different positions add up to `t`?",
    ["""
     def pair(a, t):
         have = set(a)
         return any(t - x in have for x in a)
     """, """
     def pair(a, t):
         seen = set()
         for x in a:
             if t - x in seen:
                 return True
             seen.add(x)
         return False
     """, """
     def pair(a, t):
         return any(a[i] + a[j] == t
                    for i in range(len(a))
                    for j in range(i))
     """, """
     def pair(a, t):
         b = sorted(a)
         return any(x + y == t for x, y in zip(b, b[1:]))
     """], 1,
    "The right one looks only at earlier positions, so a number never pairs with itself. The first says yes to `[5]` with t = 10. The third is correct and needs about 20 billion additions. The last checks neighbours only and misses 1 + 9 in `[1, 4, 9]`.")

ask("place-08", "B03", "read", "Each `<` deletes the character before it, if there is one. What does the program show?",
    ["d", "ad", "acd", "abcd"], 0,
    "The stack holds a, then a b, then a, then a c, then a, then nothing, then d. If you had to keep the whole stack in your head, that is normal. The lesson on stacks gives you a way to write it down.",
    """
    stack = []
    for c in "ab<c<<d":
        if c == "<":
            if stack:
                stack.pop()
        else:
            stack.append(c)
    print("".join(stack))
    """)

ask("place-09", "B04", "debug", "`a` is sorted. The function should return the first position whose value is at least `x`, or `len(a)`. For `a = [1, 3]` and `x = 2` it never returns. Which change makes it right for every sorted list?",
    ["Line 2: `lo, hi = 0, len(a) - 1`", "Line 3: `while lo <= hi:`", "Line 6: `lo = mid + 1`", "Line 8: `hi = mid - 1`"], 2,
    "At lo = 0 and hi = 1 the middle is 0 again, so `lo = mid` changes nothing. Position mid has just been ruled out, because its value is too small, so the search may start one later. The other changes either still hang or lose a possible answer.",
    """
    def first_at_least(a, x):
        lo, hi = 0, len(a)
        while lo < hi:
            mid = (lo + hi) // 2
            if a[mid] < x:
                lo = mid
            else:
                hi = mid
        return lo
    """)

ask("place-10", "B04", "reason", "To find the longest block of neighbours with a sum of at most 100, a window grows on the right. While its sum is above 100, it shrinks on the left. For which lists is this certain to be right?",
    ["Every list of whole numbers", "Lists sorted from small to large only", "Lists without repeated values", "Lists in which no number is negative"], 3,
    "The method assumes that adding an element never lowers the sum. With `[150, -80]` the whole list has the sum 70, but the window has already thrown away the 150. Sorting is not needed, and repeats do no harm.")

ask("place-11", "B05", "read", "A frog climbs one or two steps at a time and must not land on step 3. The program counts its ways to step 5. What does it show?",
    ["8", "5", "3", "2"], 3,
    "The table is 1, 1, 2, 0, 2, 2. Step 3 is worth 0, so everything after it can only build on step 2. 8 is the count without the forbidden step.",
    """
    ways = [1, 1]
    for step in range(2, 6):
        if step == 3:
            ways.append(0)
        else:
            ways.append(ways[step - 1] + ways[step - 2])
    print(ways[5])
    """)

ask("place-12", "B05", "write", "Count the blocks of neighbouring elements in `a` whose sum is exactly `k`. Numbers may be negative, and k may be 0. Which function is right?",
    ["""
     def blocks(a, k):
         seen, total, found = {0: 1}, 0, 0
         for x in a:
             total += x
             found += seen.get(total - k, 0)
             seen[total] = seen.get(total, 0) + 1
         return found
     """, """
     def blocks(a, k):
         seen, total, found = {}, 0, 0
         for x in a:
             total += x
             found += seen.get(total - k, 0)
             seen[total] = seen.get(total, 0) + 1
         return found
     """, """
     def blocks(a, k):
         seen, total, found = {0: 1}, 0, 0
         for x in a:
             total += x
             seen[total] = seen.get(total, 0) + 1
             found += seen.get(total - k, 0)
         return found
     """, """
     def blocks(a, k):
         left, total, found = 0, 0, 0
         for right in range(len(a)):
             total += a[right]
             while total > k and left <= right:
                 total -= a[left]
                 left += 1
             found += total == k
         return found
     """], 0,
    "Without the entry for the empty beginning, blocks that start at position 0 are missed. Storing before looking counts empty blocks when k is 0. The window version needs numbers that are all positive.")

ask("place-13", "B06", "reason", "In a road network with one-way roads, one road pays you 4 coins, so its cost is −4. No round trip earns money. Dijkstra's method marks a town as finished when it leaves the heap. What can happen?",
    ["Nothing bad, because no round trip earns money", "It can finish a town with a cost that is too high",
     "It runs forever", "It fails only if the paying road leaves the start"], 1,
    "A finished town is never improved. With costs S→B 2, S→A 5 and A→B −4, town B is finished at 2, although 5 − 4 = 1 is cheaper. The rule against earning round trips makes shortest costs well defined. It does not make them easy to find in this order.")

ask("place-14", "B06", "debug", "Friends form groups, and `p[x]` points from a person towards the leader of the group. After `join(p, 0, 1)` and `join(p, 0, 2)` the persons 1 and 2 should be in one group, but they are not. Which change is right for every sequence of joins?",
    ["Line 7: `p[b] = a`", "Line 7: `p[a] = find(p, b)`", "Line 3: `x = p[p[x]]`", "Line 7: `p[find(p, a)] = find(p, b)`"], 3,
    "The second join overwrites the pointer from 0 to 1, and the first join is lost. Joining the two leaders keeps everything below them. Swapping the roles repairs this one example and then loses the first join of (0, 2) and (1, 2).",
    """
    def find(p, x):
        while p[x] != x:
            x = p[x]
        return x

    def join(p, a, b):
        p[a] = b
    """)

ask("place-15", "B07", "write", "In a tree, each node `v` has a value that is not negative and a list `kids[v]`. Choose nodes with the largest total value so that no chosen node is the parent of another. Each function returns two totals for the part below v: v chosen, v not chosen. Which one is right?",
    ["""
     def best(v):
         take, skip = value[v], 0
         for c in kids[v]:
             t, s = best(c)
             take += s
             skip += t
         return take, skip
     """, """
     def best(v):
         take, skip = value[v], 0
         for c in kids[v]:
             t, s = best(c)
             take += max(t, s)
             skip += max(t, s)
         return take, skip
     """, """
     def best(v):
         take, skip = value[v], 0
         for c in kids[v]:
             t, s = best(c)
             take += s
             skip += max(t, s)
         return take, skip
     """, """
     def best(v):
         take, skip = value[v], 0
         for c in kids[v]:
             t, s = best(c)
             take = max(take, value[v] + s)
             skip = max(skip, t, s)
         return take, skip
     """], 2,
    "If v is chosen, every child must stay out. If v is not chosen, each child decides for itself, and staying out can be better for it. The first version forces the child in. The last one keeps a single child instead of adding all of them.")

ask("place-16", "B07", "reason", "A fixed list has 200,000 numbers. You get 200,000 questions at once: how many different values lie between positions l and r? Which plan is right and fast enough?",
    ["Sort the questions by r. Walk to the right, keep a 1 at the last place of each value so far, and sum the ones from l to r with a Fenwick tree",
     "Store how many different values each beginning of the list has, and subtract two of these counts",
     "Build a segment tree in which each node stores its number of different values, and add the parts",
     "Put the numbers from l to r into a set for each question"], 0,
    "Counts of different values cannot be subtracted or added, because the parts may share values. A set per question is right but can touch 200,000 numbers 200,000 times. Knowing all questions in advance lets you answer them in the order that suits the data.")

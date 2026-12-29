"""Reference shelf: Python 3.14. Every python block is a complete program."""
reference = []


def page(id, shelf, title, body):
    reference.append(dict(id=id, shelf=shelf, title=title, body=body))


page("ref-py-syntax", "Python", "Python on one page", r'''
Python 3.14. Indentation is part of the grammar: four spaces for each level, the same everywhere in a block.

**Names, conditions, loops**

```python
count = 3                      # a name for a value
name, age = "Mina", 31         # two at once

if age >= 65:
    group = "senior"
elif age >= 18:
    group = "adult"
else:
    group = "child"
print(name, group)             # Mina adult

for i in range(count):         # 0, 1, 2
    if i == 1:
        continue               # skip to the next turn
    print("turn", i)

while count > 0:
    count -= 1
print(count)                   # 0
```

**Walking through a row**

```python
fruit = ["fig", "plum", "pear"]
for position, item in enumerate(fruit):
    print(position, item)

for item, price in zip(fruit, [3, 1, 2]):
    print(item, price)

long_ones = [f for f in fruit if len(f) == 4]
print(long_ones)               # ['plum', 'pear']
```

**Functions**

```python
def share(total, people=2):
    """Whole share for each person, and what is left."""
    return total // people, total % people

each, rest = share(17, 5)
print(each, rest)              # 3 2
print(share(9))                # (4, 1)
```

| You want | You write |
|---|---|
| equal, not equal | `a == b`, `a != b` |
| between | `low <= x < high` |
| both, either, not | `and`, `or`, `not` |
| one of two values | `"yes" if ok else "no"` |
| the same object | `a is b`, mostly for `x is None` |
| nothing here yet | `pass` |

These count as false in a condition: `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`. Everything else you meet as a beginner counts as true, including the text `"0"`.
''')

page("ref-py-text", "Python", "Working with text", r'''
Python 3.14. A string cannot be changed. Every method below returns a new one and leaves the old one as it was.

| Task | Code | Result |
|---|---|---|
| length | `len("tram")` | `4` |
| one character | `"tram"[0]`, `"tram"[-1]` | `t`, `m` |
| a part | `"tram"[1:3]` | `ra` |
| backwards | `"tram"[::-1]` | `mart` |
| find | `"tram".find("a")` | `2`, or `-1` if missing |
| contained | `"ra" in "tram"` | `True` |
| replace all | `"a-b-c".replace("-", "")` | `abc` |
| trim the ends | `"  hi ".strip()` | `hi` |
| case | `"Hi".lower()`, `"Hi".upper()` | `hi`, `HI` |

**Split and join**

```python
line = "4  7 12"
print(line.split())            # ['4', '7', '12']
print(line.split(" "))         # ['4', '', '7', '12']
print("-".join(["a", "b"]))    # a-b
print(sum(int(x) for x in line.split()))   # 23
```

`split()` without an argument treats any run of spaces, tabs and line ends as one gap. `split(" ")` cuts at every single space and leaves empty texts.

**Putting values into text**

```python
name, share, n = "Ida", 2 / 3, 7
print(f"{name}: {share:.2f}")  # Ida: 0.67
print(f"{n:03}")               # 007
print(f"[{n:>4}] [{n:<4}]")    # [   7] [7   ]
print(f"{n:b} {255:x} {1234567:,}")   # 111 ff 1,234,567
```

**Characters and numbers**

```python
print(ord("a"), chr(100))      # 97 d
print(ord("e") - ord("a"))     # 4
print("7".isdigit(), "x7".isdigit(), "x7".isalnum())   # True False True
print("é".encode("utf-8"))     # b'\xc3\xa9'
```

**Building long text.** Adding pieces with `+=` in a loop may copy the text again and again. Collect the pieces in a list and call `"".join(pieces)` once at the end.

**Watch out.** `strip("ab")` removes any of the characters a and b from both ends, not the text ab. Use `removeprefix` and `removesuffix` for whole texts.
''')

page("ref-py-lists", "Python", "Lists, tuples and slices", r'''
Python 3.14. A list keeps references to its elements in order. Costs are for a list with n elements.

| Task | Code | Cost |
|---|---|---|
| read or replace | `a[i]`, `a[i] = x` | O(1) |
| add at the end | `a.append(x)` | O(1) amortized |
| remove the last | `a.pop()` | O(1) amortized |
| insert or remove in front | `a.insert(0, x)`, `a.pop(0)` | O(n) |
| is it in there | `x in a`, `a.index(x)`, `a.count(x)` | O(n) |
| add many | `a.extend(b)` | O(length of b) amortized |
| sort | `a.sort()`, `sorted(a)` | O(n log n) comparisons |
| smallest, largest, sum | `min(a)`, `max(a)`, `sum(a)` | O(n) |

**Slices** have a start that is included, an end that is not, and an optional step. A slice is a new list and costs as much as it is long.

```python
a = [10, 20, 30, 40, 50]
print(a[1:3])                  # [20, 30]
print(a[:2], a[2:])            # [10, 20] [30, 40, 50]
print(a[-2:])                  # [40, 50]
print(a[::2], a[::-1])         # [10, 30, 50] [50, 40, 30, 20, 10]
print(a[3:99])                 # [40, 50], a slice never raises IndexError
```

**Sorting by a rule**

```python
people = [("Bo", 7), ("Ana", 9), ("Cy", 7)]
people.sort(key=lambda p: (-p[1], p[0]))   # score falling, then name
print(people)                  # [('Ana', 9), ('Bo', 7), ('Cy', 7)]

order = sorted(range(3), key=lambda i: people[i][0])
print(order)                   # [0, 1, 2]
```

Sorting is stable: elements with equal keys keep the order they had.

**Tables.** Build each row on its own.

```python
rows, cols = 2, 3
grid = [[0] * cols for _ in range(rows)]
grid[0][1] = 5
print(grid)                    # [[0, 5, 0], [0, 0, 0]]
print(list(zip(*grid)))        # [(0, 0), (5, 0), (0, 0)]
```

**Tuples** cannot be changed and compare from left to right: `(2, 9) < (3, 1)` is true. Use them as dictionary keys, set elements and sort keys. A tuple with one element needs a comma: `(5,)`.
''')

page("ref-py-dicts", "Python", "Dictionaries, sets and counters", r'''
Python 3.14. Keys and set elements must be hashable, which rules out lists, dictionaries and sets. Use a tuple or a `frozenset` in their place. Costs are average values and assume that the hashes are spread well.

| Task | Code | Cost |
|---|---|---|
| store, read | `d[k] = v`, `d[k]` | O(1) |
| read with a default | `d.get(k, 0)` | O(1) |
| is the key there | `k in d` | O(1) |
| remove | `del d[k]`, `d.pop(k, None)` | O(1) |
| walk through | `for k, v in d.items():` | O(n) |
| add to a set, ask a set | `s.add(x)`, `x in s` | O(1) |

A dictionary keeps the order in which keys were first added. A set has no order you may rely on.

```python
stock = {"tea": 4, "rice": 0}
stock["salt"] = 9
print(stock.get("oil", 0))     # 0
print(list(stock))             # ['tea', 'rice', 'salt']
print(max(stock, key=stock.get))   # salt
print({k: v for k, v in stock.items() if v})   # {'tea': 4, 'salt': 9}
```

**Counting and grouping**

```python
from collections import Counter, defaultdict

votes = Counter("abacab")
print(votes["a"], votes["z"])  # 3 0
print(votes.most_common(2))    # [('a', 3), ('b', 2)]

by_length = defaultdict(list)
for w in ["to", "be", "or", "not"]:
    by_length[len(w)].append(w)
print(dict(by_length))         # {2: ['to', 'be', 'or'], 3: ['not']}
```

**Set arithmetic**

```python
a, b = {1, 2, 3}, {3, 4}
print(a | b, a & b)            # {1, 2, 3, 4} {3}
print(a - b, a ^ b)            # {1, 2} {1, 2, 4}
print({3} <= a, a.isdisjoint({7, 8}))   # True True
```

**Watch out**

- `{}` is an empty dictionary. An empty set is `set()`.
- Adding or removing keys while you loop over the same dictionary raises `RuntimeError`. Loop over `list(d)` in that case.
- `1`, `1.0` and `True` are equal and have the same hash, so they are one and the same key.
''')

page("ref-py-input", "Python", "Reading input and printing results", r'''
Python 3.14. The programs here read from a prepared text so that you can run them as they are. In a real task, delete the two lines that set `sys.stdin`.

| Input | Code |
|---|---|
| one whole number | `n = int(input())` |
| several on a line | `a, b = map(int, input().split())` |
| a list on a line | `a = list(map(int, input().split()))` |
| a word or a line of text | `s = input()` |
| n lines | `rows = [input() for _ in range(n)]` |
| a grid of characters | `grid = [list(input()) for _ in range(n)]` |

**A large input.** Read everything at once, split it, and walk through the pieces. This is much faster than calling `input()` 200,000 times.

```python
import io, sys
sys.stdin = io.StringIO("3\n10 20 30\n2\n1 3\n")

data = iter(sys.stdin.read().split())
n = int(next(data))
a = [int(next(data)) for _ in range(n)]
q = int(next(data))
print(a, [a[int(next(data)) - 1] for _ in range(q)])   # [10, 20, 30] [10, 30]
```

**Until the input ends**

```python
import io, sys
sys.stdin = io.StringIO("5\n\n8\n")

total = 0
for line in sys.stdin:
    if line.strip():           # skip empty lines
        total += int(line)
print(total)                   # 13
```

**Printing**

```python
a = [3, 1, 2]
print(*a)                      # 3 1 2
print(*a, sep=", ")            # 3, 1, 2
print("no line end", end="; ")
print(f"{2 / 3:.4f}")          # 0.6667
# one string, one write, one line for each element
print("\n".join(map(str, a)))
```

For many lines, collect them in a list and print once. When another program is waiting for your line, write `print(x, flush=True)`, because output may otherwise sit in a buffer.

**Common errors**

- `ValueError: invalid literal for int()` often means that the line holds several numbers. Split first.
- `EOFError` means that you asked for more lines than there are.
- `input()` removes the line end. Lines from `sys.stdin` keep it, so use `strip()` or `split()`.
''')

page("ref-py-functions", "Python", "Functions, names and generators", r'''
Python 3.14.

**Ways to receive arguments**

```python
def label(text, width=10, *, fill="."):
    return text.ljust(width, fill)

print(label("tea"))            # tea.......
print(label("tea", 5, fill="-"))   # tea--

def largest(first, *others):
    return max((first, *others))

print(largest(4, 9, 2))        # 9
```

Everything after `*` must be given by name. That keeps calls readable.

**Defaults are made once.** The list below belongs to the function and is shared by all calls. The second version makes a new one each time.

```python
def bad(x, seen=[]):
    seen.append(x)
    return seen

def good(x, seen=None):
    seen = [] if seen is None else seen
    seen.append(x)
    return seen

print(bad(1), bad(2))          # [1, 2] [1, 2]
print(good(1), good(2))        # [1] [2]
```

**Which name is meant.** Python looks inside the function, then in the functions around it, then in the file, then among the built-in names. Assigning to a name anywhere in a function makes it local there.

```python
def counter():
    n = 0
    def step():
        nonlocal n             # change the n of counter()
        n += 1
        return n
    return step

tick = counter()
tick()
print(tick())                  # 2
```

**Generators** produce values on demand. `yield` hands out one value and pauses the function.

```python
from itertools import islice

def squares():
    n = 1
    while True:
        yield n * n
        n += 1

print(list(islice(squares(), 4)))   # [1, 4, 9, 16]
print(sum(x * x for x in range(4)))   # 14
```

A generator can be walked through once. The second time it is empty.

**Remembering answers**

```python
from functools import cache

@cache
def paths(r, c):
    return 1 if r == 0 or c == 0 else paths(r - 1, c) + paths(r, c - 1)

print(paths(16, 16))           # 601080390
```

`@cache` needs hashable arguments, and the result must depend on nothing else.

**Recursion depth.** Python stops at about 1,000 nested calls with `RecursionError`. You can raise the limit with `sys.setrecursionlimit`, or keep your own stack in a list, which is safer for paths of 100,000 nodes.
''')

page("ref-py-exceptions", "Python", "Exceptions and files", r'''
Python 3.14.

**Catch what you can handle, and nothing more**

```python
def read_amount(text):
    try:
        value = int(text)
    except ValueError:
        return None            # not a number: the caller decides
    else:
        return value           # runs only if nothing went wrong

print(read_amount("12"), read_amount("a dozen"))   # 12 None
```

`finally:` runs in every case, with or without an error, and even after a `return`. Use it to release something. A plain `except:` also catches the signal of Control-C, so name the kind of error.

**Raise your own**

```python
def withdraw(balance, amount):
    if amount <= 0:
        raise ValueError(f"amount must be positive, got {amount}")
    if amount > balance:
        raise ValueError(f"only {balance} available")
    return balance - amount

try:
    withdraw(50, 80)
except ValueError as e:
    print(e)                   # only 50 available
```

| Exception | Usual cause |
|---|---|
| `NameError` | a typing mistake, or a name used before it was set |
| `TypeError` | the wrong kind of value, or the wrong number of arguments |
| `ValueError` | the right kind, but not a legal value |
| `IndexError` | a position outside the row |
| `KeyError` | a key that is not in the dictionary |
| `AttributeError` | a method the object does not have, often because it is `None` |
| `ZeroDivisionError` | a divisor that can be 0 |
| `RecursionError` | a base case that is never reached |
| `FileNotFoundError` | a wrong path, or another working folder than you think |

**Files.** `with` closes the file even if an exception is raised in between. Name the encoding.

```python
import pathlib, tempfile

with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "notes.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write("tea\nrice\n")
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, start=1):
            print(number, line.rstrip("\n"))
    print(path.read_text(encoding="utf-8").split())   # ['tea', 'rice']
```

Mode `"w"` empties an existing file at once. `"a"` writes at the end, `"x"` refuses if the file exists.
''')

page("ref-py-library", "Python", "Standard library tools worth knowing", r'''
Python 3.14. Nothing here needs an installation.

**Priority queue: heapq.** The smallest element is always at position 0. Push and pop take O(log n), `heapify` O(n).

```python
import heapq
jobs = []
for item in [(5, "wash"), (1, "call"), (3, "cook")]:
    heapq.heappush(jobs, item)
print(heapq.heappop(jobs))     # (1, 'call')
print(jobs[0])                 # (3, 'cook')
print(heapq.nlargest(2, [4, 9, 1, 7]))   # [9, 7]

largest_first = [4, 9, 1]
heapq.heapify_max(largest_first)         # new in Python 3.14
print(heapq.heappop_max(largest_first))  # 9
```

**Two open ends: deque.** Adding and removing at both ends is O(1). Reading the middle is O(n).

```python
from collections import deque
line = deque([1, 2, 3])
line.append(4)
line.appendleft(0)
print(line.popleft(), line.pop(), list(line))   # 0 4 [1, 2, 3]
last = deque(maxlen=2)
last.extend("abc")
print(list(last))              # ['b', 'c']
```

**Searching a sorted list: bisect.** O(log n) for the search. Inserting with `insort` still moves elements, so it is O(n).

```python
from bisect import bisect_left, bisect_right
a = [2, 5, 5, 8]
print(bisect_left(a, 5), bisect_right(a, 5))    # 1 3
print(bisect_right(a, 5) - bisect_left(a, 5))   # 2, how often 5 occurs
```

**Combinations: itertools**

```python
from itertools import accumulate, combinations, groupby, pairwise, permutations, product
print(list(combinations("abc", 2)))    # [('a', 'b'), ('a', 'c'), ('b', 'c')]
print(len(list(permutations(range(4)))), len(list(product([0, 1], repeat=5))))   # 24 32
print(list(accumulate([3, 1, 4])))     # [3, 4, 8]
print(list(pairwise([3, 1, 4])))       # [(3, 1), (1, 4)]
print([(k, len(list(g))) for k, g in groupby("aabccc")])   # [('a', 2), ('b', 1), ('c', 3)]
```

`groupby` joins only equal neighbours. Sort first if you want all equal values together.

**Whole-number mathematics: math**

```python
import math
print(math.gcd(18, 24), math.lcm(4, 6))    # 6 12
print(math.isqrt(99), math.comb(5, 2))     # 9 10
print(math.prod([2, 3, 7]), math.inf > 10**100)   # 42 True
print(pow(3, 200, 13), pow(3, -1, 13))     # 9 9
```

`math.isqrt` is exact for any size. `int(x ** 0.5)` is not, because it goes through a float.
''')

page("ref-py-traps", "Python", "Traps in Python", r'''
Python 3.14. Each program shows the surprise first and the repair after it.

**Two names, one list**

```python
plan = ["mon", "tue"]
backup = plan
plan.append("wed")
print(backup)                  # ['mon', 'tue', 'wed']
backup = plan[:]               # a copy of the outer list
plan.append("thu")
print(len(backup), len(plan))  # 3 4
```

**Rounding goes to the even neighbour at exactly one half**

```python
print(round(0.5), round(1.5), round(2.5))   # 0 2 2
print((5 + 1) // 2)            # 3, half up for a non-negative whole number divided by 2
```

**A slash makes a float, and floats lose large whole numbers**

```python
n = 10**17 + 2
print(int(n / 2))              # 50000000000000000
print(n // 2)                  # 50000000000000001
print(2**53 == 2.0**53, 2**53 + 1 == 2.0**53 + 1)   # True False
```

**Changing a list while walking through it**

```python
a = [1, 1, 2]
for x in a:
    if x == 1:
        a.remove(x)
print(a)                       # [1, 2]
print([x for x in [1, 1, 2] if x != 1])   # [2]
```

**Functions made in a loop see the last value**

```python
late = [lambda: i for i in range(3)]
fixed = [lambda i=i: i for i in range(3)]
print([f() for f in late], [f() for f in fixed])   # [2, 2, 2] [0, 1, 2]
```

**Comparing with `is`.** `is` asks whether two names mean the same object. Two equal numbers may or may not be one object, depending on how Python stored them. Use `==` for values and `is` only for `None`.

**An iterator is used up**

```python
squares = map(lambda x: x * x, [1, 2, 3])
print(sum(squares), sum(squares))   # 14 0
```

**Very long numbers as text.** Converting a whole number with more than 4,300 digits to text or back raises `ValueError` by default. That protects programs from hostile input. If you need it, call `sys.set_int_max_str_digits(0)`.

**Your file has the name of a module.** A file called `random.py` or `heapq.py` in your folder hides the real module. The symptom is an `AttributeError` for a function that surely exists.
''')

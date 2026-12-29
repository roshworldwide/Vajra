"""Reference shelf: what operations cost, and ideas that carry over between languages."""
reference = []


def page(id, shelf, title, body):
    reference.append(dict(id=id, shelf=shelf, title=title, body=body))


page("ref-cost-operations", "Costs", "What common operations cost", r'''
Python 3.14 (CPython), C++20, Rust 2021. n is the number of elements in the container. The costs assume that comparing or hashing one element takes constant time. For long texts, multiply by their length.

| Operation | Python | C++ | Rust | Cost |
|---|---|---|---|---|
| read position i | `a[i]` | `a[i]` | `v[i]` | O(1) |
| add at the end | `append` | `push_back` | `push` | O(1) amortized |
| add in front | `insert(0, x)` | `insert(begin(), x)` | `insert(0, x)` | O(n) |
| both ends | `deque` | `std::deque` | `VecDeque` | O(1) |
| search an unsorted row | `x in a` | `std::find` | `contains` | O(n) |
| search a sorted row | `bisect_left` | `lower_bound` | `binary_search` | O(log n) |
| hashed lookup | `dict`, `set` | `unordered_map` | `HashMap` | O(1) on average, O(n) worst |
| ordered lookup | no built-in tree | `std::map` | `BTreeMap` | O(log n) |
| next smallest | `heapq` | `priority_queue` | `BinaryHeap` | O(log n) |
| build a heap | `heapify` | `make_heap` | `BinaryHeap::from` | O(n) |
| sort | `sort` | `std::sort` | `sort` | O(n log n) |
| copy a part of length k | `a[i:i + k]` | `vector(it, it + k)` | `to_vec` | O(k) |

**What amortized means here.** A growing row now and then moves to a larger place, which costs O(n). Those moves are so rare that n additions together cost O(n). One single addition can still be slow.

**What average means here.** The bound needs keys that spread over the table. With many colliding keys a lookup gets slow. Rust's `HashMap` uses a random starting value to make hostile inputs hard to prepare. Python does this for text, but not for whole numbers.

**Hidden loops.** One line can hide n steps. In the first loop, `x in seen` looks through a list.

```python
def steps(n):
    slow = fast = 0
    seen = []
    for x in range(n):
        slow += len(seen)      # what "x in seen" compares when x is new
        seen.append(x)
        fast += 1              # what a set needs on average
    return slow, fast

print(steps(1000))             # (499500, 1000)
```

Other hidden loops: `a[1:]` in a recursion, `min(a)` inside a loop, `text += piece` in a loop, `a.count(x)` for each x.
''')

page("ref-cost-budget", "Costs", "From the input size to a method", r'''
Read the largest n in the statement first. The table is a rule of thumb for about one second. It assumes 10⁸ simple steps in C++ or Rust and about 10⁷ in plain Python 3.14. Your machine and the cost of one step can move this by a factor of ten.

| Growth | C++, Rust: n up to about | Python: n up to about | Typical source |
|---|---|---|---|
| n! | 11 | 9 or 10 | all orders |
| 2ⁿ · n | 22 | 19 | all subsets |
| n³ | 450 | 200 | three nested loops |
| n² | 10,000 | 3,000 | all pairs |
| n √n | 200,000 | 45,000 | blocks of size √n |
| n log n | 5,000,000 | 500,000 | sorting, a tree or heap for each element |
| n | 10⁸ | 10⁷ | one pass |
| log n | any size | any size | halving |

**Check the table yourself**

```python
import math

def largest(cost, budget):
    lo, hi = 1, 2
    while cost(hi) <= budget:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if cost(mid) <= budget else (lo, mid)
    return lo

for name, cost in [("n!", math.factorial), ("2^n n", lambda n: 2**n * n),
                   ("n^3", lambda n: n**3), ("n^2", lambda n: n * n)]:
    print(name, largest(cost, 10**8), largest(cost, 10**7))
```

It shows 11 and 10 for n!, 22 and 19 for 2ⁿ · n, 464 and 215 for n³, 10000 and 3162 for n².

**Several limits.** With n and q both up to 200,000, O(n · q) means 4 · 10¹⁰ steps, far too many. O((n + q) log n) is about 7 · 10⁶.

**What the big O leaves out**

- The constant factor. Built-in functions such as `sum`, `sort` and `count` run compiled code and can be many times faster than the same loop in Python.
- Memory order. Walking along a row is much faster than jumping around, although both are O(n).
- Small n. For ten elements the simple method often wins, and it is easier to get right.

A small limit is a hint as well. If n is at most 20, the setter probably expects you to go through all subsets.
''')

page("ref-cost-memory", "Costs", "How much memory will it take", r'''
Multiply the number of elements by the size of one, before you write the program. The sizes in the table hold on a 64-bit Mac with C++20 and Rust 2021. The Python figures are for CPython 3.14.

| Element | C++, Rust | Python |
|---|---|---|
| a small whole number | 4 bytes (`int`, `i32`) | 8 bytes in the list, plus 28 for the number object if it is not a shared one |
| a large whole number | 8 bytes (`long long`, `i64`) | 8 plus 32 or more |
| a decimal number | 8 bytes (`double`, `f64`) | 8 plus 24 |
| a yes or no | 1 byte (`bool`) | 8, `True` and `False` are shared |
| a million numbers in a row | about 4 MB | about 8 to 40 MB |

```python
import sys
from array import array

print(sys.getsizeof(1000), sys.getsizeof(2.5))   # 28 24
row = list(range(1000, 2000))
print(sys.getsizeof(row) >= 8 * len(row))        # True
packed = array("q", row)                         # 8 bytes for each number, no objects
print(packed.itemsize * len(packed))             # 8000
flags = bytearray(1000)                          # 1 byte for each flag
print(len(flags), flags[0])                      # 1000 0
```

`sys.getsizeof` counts the container only, not the objects inside it.

**Quick estimates**

- A table of 5,000 by 5,000 `int` values: 25 · 10⁶ · 4 bytes = 100 MB.
- A graph with 200,000 nodes and 400,000 edges, stored in both directions in C++: 800,000 neighbours of 4 bytes and 200,000 vectors of 24 bytes each, about 8 MB, plus unused room in the vectors.
- All pairs of 100,000 elements: 5 · 10⁹ entries. Do not store them.

**Ways to need less**

- Keep only the last row of a table if the next row looks no further back.
- Use generators and read line by line, instead of holding a whole file.
- Let go of large objects when you are done. A list that some name still reaches is still in memory.
- In C++ and Rust, choose the smallest type that surely fits. In Python, use `array` or `bytearray` for very long rows of small numbers.

**Peak, not final.** What counts is the largest amount alive at one moment. Sorting a copy, or building the new table before the old one is released, can double it.
''')

page("ref-idea-side-by-side", "Ideas", "The same program in three languages", r'''
Python 3.14, C++20 and Rust 2021. The task: for each different word, how often does it occur? Show the words in alphabetical order. All three print `rice 1` and `tea 2`.

```python
from collections import Counter

words = "tea rice tea".split()
for word, n in sorted(Counter(words).items()):
    print(word, n)
```

```cpp
#include <iostream>
#include <map>
#include <sstream>
#include <string>

int main() {
    std::istringstream in("tea rice tea");
    std::map<std::string, int> count;
    for (std::string w; in >> w;) ++count[w];
    for (const auto& [word, n] : count) std::cout << word << " " << n << "\n";
}
```

```rust
use std::collections::BTreeMap;

fn main() {
    let mut count = BTreeMap::new();
    for w in "tea rice tea".split_whitespace() {
        *count.entry(w).or_insert(0) += 1;
    }
    for (word, n) in &count {
        println!("{} {}", word, n);
    }
}
```

| Idea | Python | C++ | Rust |
|---|---|---|---|
| a new name | `x = 5` | `int x = 5;` | `let mut x = 5;` |
| count to n | `for i in range(n):` | `for (int i = 0; i < n; ++i)` | `for i in 0..n` |
| endless loop | `while True:` | `while (true)` | `loop` |
| add to a row | `a.append(x)` | `a.push_back(x);` | `a.push(x);` |
| last element | `a[-1]` | `a.back()` | `a[a.len() - 1]` |
| sort falling | `a.sort(reverse=True)` | `std::ranges::sort(a, std::greater{});` | `a.sort(); a.reverse();` |
| swap | `a, b = b, a` | `std::swap(a, b);` | `std::mem::swap(&mut a, &mut b);` |
| nothing there | `None` | `std::nullopt` | `None` |
| text and number | `f"{n} km"` | `std::to_string(n) + " km"` | `format!("{} km", n)` |
| a small record | `@dataclass` | `struct` | `struct` |

**The differences that matter are not the signs**

- `b = a` for a row: Python gives the same row a second name. C++ copies it. Rust hands it over, and `a` can no longer be used.
- The map keeps its keys sorted in the C++ and Rust versions above. Python's dictionary keeps the order of arrival, so the program sorts at the end.
- A position outside the row raises an exception in Python, stops the program in Rust, and is undefined in C++.
''')

page("ref-idea-numbers", "Ideas", "Division, remainders and number limits", r'''
Python 3.14, C++20 and Rust 2021 agree on positive numbers and disagree as soon as a sign or a large value appears.

| Expression | Python | C++ | Rust |
|---|---|---|---|
| whole part of 7 by 2 | `7 // 2` is 3 | `7 / 2` is 3 | `7 / 2` is 3 |
| whole part of −7 by 2 | `-7 // 2` is −4 | `-7 / 2` is −3 | `-7 / 2` is −3 |
| remainder of −7 by 2 | `-7 % 2` is 1 | `-7 % 2` is −1 | `-7 % 2` is −1 |
| remainder from 0 to m − 1 | `x % m` | `((x % m) + m) % m` | `x.rem_euclid(m)` |
| decimal result | `7 / 2` is 3.5 | `7.0 / 2` | `7.0 / 2.0` |
| dividing by zero | `ZeroDivisionError` | undefined for whole numbers | the program stops |

**Rounding up** without decimals, for a ≥ 0 and b > 0: `(a + b - 1) / b`, in Python with `//`.

```python
for a in (0, 9, 10, 11):
    print((a + 9) // 10, end=" ")
print()
print(-(-11 // 10))            # 2, the same idea with Python's rounding down
```

**Limits of the types**

| Type | Largest value | Roughly |
|---|---|---|
| `int`, `i32` | 2,147,483,647 | 2 · 10⁹ |
| `unsigned`, `u32` | 4,294,967,295 | 4 · 10⁹ |
| `long long`, `i64` | 9,223,372,036,854,775,807 | 9 · 10¹⁸ |
| `u64` | 18,446,744,073,709,551,615 | 1.8 · 10¹⁹ |
| `i128` in Rust | 2¹²⁷ − 1 | 1.7 · 10³⁸ |
| Python `int` | limited by memory | |
| exact whole numbers in a `double` | 9,007,199,254,740,992 | 9 · 10¹⁵ |

**Before you multiply,** estimate the largest product. Two factors up to 10⁵ give 10¹⁰, too much for 32 bits. Two factors up to 10⁹ + 7 give about 10¹⁸, which still fits in 64 bits.

```rust
fn main() {
    let m: u64 = 1_000_000_007;
    let (a, b) = (999_999_999u64, 888_888_888u64);
    println!("{}", a * b % m); // 888888952
    println!("{}", (3i64 - 5).rem_euclid(m as i64)); // 1000000005
}
```

**Subtracting modulo m** can give a negative number in C++ and Rust. Add m before you take the remainder again.
''')

page("ref-idea-choose", "Ideas", "Questions that lead to a method", r'''
A word in the statement never chooses the method. The structure does. Answer these questions in order and write the answers down.

1. What exactly is printed: a number, yes or no, a construction, a count?
2. How large is the input, and how large are the values? Is a negative value or a repeated value allowed?
3. Is a block of neighbours asked for, any selection in order, or any set?
4. Does the data change between questions? Are all questions known in advance?
5. What does the plain solution do, and which work does it repeat?

| What you find | What to test first | What must be true |
|---|---|---|
| block of neighbours, sum or count condition | sliding window | adding an element never repairs a violated condition |
| block with an exact sum, signs mixed | prefix sums with a dictionary | the sum of a block is a difference of two prefixes |
| smallest x that works | binary search on x | once it works, it keeps working for larger x |
| a pair with some property | sort, then two pointers, or a dictionary | sorting loses positions, so store them if they are asked for |
| fewest steps, all steps cost the same | breadth-first search | the state is complete |
| cheapest route, costs not negative | Dijkstra | no negative cost |
| the best over a choice at each position | dynamic programming | the rest depends on the state only |
| take the best now | greedy | an exchange argument |
| groups that merge | union-find | groups never split |
| ranges and changes, mixed | Fenwick tree or segment tree | two halves can be combined |
| n at most 20 | all subsets | 2ⁿ times the work for one subset fits |

**Break the weaker idea.** Before you write a greedy method, try to find an input of three or four elements that defeats it. A short program that compares it with all possibilities does this in seconds.

```python
from itertools import product

def largest_first(coins, goal):
    used = 0
    for c in sorted(coins, reverse=True):
        used, goal = used + goal // c, goal % c
    return used

def surely(coins, goal):
    return min(sum(k) for k in product(range(goal + 1), repeat=len(coins))
               if sum(a * b for a, b in zip(k, coins)) == goal)

for goal in range(1, 12):
    if largest_first([1, 5, 8], goal) != surely([1, 5, 8], goal):
        print(goal, largest_first([1, 5, 8], goal), surely([1, 5, 8], goal))
        break
```

It prints `10 3 2`: for 10 the largest coin first gives 8 + 1 + 1, while 5 + 5 needs two.

**If nothing fits,** solve the smallest cases by hand and look at how the answer changes from one size to the next.
''')

page("ref-idea-input", "Ideas", "Reading a large input in C++ and Rust", r'''
C++20 and Rust 2021. The Python version is on the page about reading input. The programs below read a count n and then n numbers. They accept an empty input, so that you can run them as they are.

**C++.** Two lines make `std::cin` fast. After them, do not mix it with `scanf` or `printf`.

```cpp
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n = 0;
    std::cin >> n;
    std::vector<long long> a(n);
    for (auto& x : a) std::cin >> x;

    long long total = 0;
    for (long long x : a) total += x;
    std::cout << total << "\n";
}
```

- `>>` skips spaces and line ends. `std::getline(std::cin, s)` reads a whole line.
- After `std::cin >> n`, the rest of that line is still waiting. Before the first `getline`, call `std::cin.ignore(1000, '\n')`, or read an empty line.
- `while (std::cin >> x)` runs until the input ends.

**Rust.** Read everything into one `String`, then split it.

```rust
use std::fmt::Write;
use std::io::{self, Read};

fn main() {
    let mut text = String::new();
    io::stdin().read_to_string(&mut text).unwrap();
    let mut it = text.split_ascii_whitespace().map(|x| x.parse::<i64>().unwrap());

    let n = it.next().unwrap_or(0) as usize;
    let a: Vec<i64> = it.by_ref().take(n).collect();

    let mut out = String::new();
    writeln!(out, "{}", a.iter().sum::<i64>()).unwrap();
    print!("{}", out); // one write at the end
}
```

- If the input mixes words and numbers, leave out the `map` and call `it.next().unwrap().parse()` with the type you expect.
- For a grid of characters, `line.as_bytes()` gives a row in which `row[c]` works.
- `lines()` removes the line end. `read_line` keeps it, so `trim()` first.

**When you talk to another program,** every answer must leave at once. In C++ write `std::cout << x << std::endl;`, and do not turn the tie off. In Rust call `io::stdout().flush().unwrap()` after each answer. In Python use `print(x, flush=True)`.

**Test the format before the idea.** Print what you have read for the first example. A wrong reading looks exactly like a wrong algorithm.
''')
